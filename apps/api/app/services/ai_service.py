from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field, ValidationError

from app.core.config import settings
from app.schemas.common import (
    AiGeneratePayload,
    AiQuestionDraft,
    AiRecommendationOut,
    QuestionOption,
    UserProfile,
)


class AiQuestionDraftBatch(BaseModel):
    questions: list[AiQuestionDraft] = Field(
        description="AI 生成的题目草稿列表，数量必须与请求 count 一致。"
    )


_JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*\n?(.*?)\n?```", re.DOTALL)


def _extract_json(text: str) -> str:
    """从 LLM 响应中提取 JSON，处理被 markdown 代码块包裹的情况。"""
    text = text.strip()
    match = _JSON_BLOCK_RE.search(text)
    if match:
        return match.group(1).strip()
    # 尝试找到第一个 { 或 [ 到最后一个 } 或 ]
    start = text.find("{")
    if start == -1:
        start = text.find("[")
    if start == -1:
        return text
    end = text.rfind("}")
    if end == -1:
        end = text.rfind("]")
    if end > start:
        return text[start : end + 1]
    return text


_GENERATION_JSON_SCHEMA = """\
{{
  "questions": [
    {{
      "title": "题目标题",
      "stem": "题目正文",
      "type": "single_choice",
      "difficulty": "easy",
      "options": [
        {{"id": "A", "label": "A", "content": "选项内容"}},
        {{"id": "B", "label": "B", "content": "选项内容"}},
        {{"id": "C", "label": "C", "content": "选项内容"}},
        {{"id": "D", "label": "D", "content": "选项内容"}}
      ],
      "answer": ["B"],
      "explanation": "解析说明",
      "knowledgePoints": ["知识点1", "知识点2"]
    }}
  ]
}}"""

_RECOMMENDATION_JSON_SCHEMA = """\
{{
  "title": "推荐标题",
  "description": "推荐描述"
}}"""


@dataclass
class LangChainAiService:
    async def generate_questions(
        self,
        payload: AiGeneratePayload,
        user: UserProfile,
    ) -> list[AiQuestionDraft]:
        fallback = self._fallback_questions(payload)
        chain = self._build_generation_chain()
        if chain is None:
            return fallback

        try:
            raw = await chain.ainvoke(
                {
                    "user_name": user.name,
                    "subject": payload.subject,
                    "chapter": payload.chapter,
                    "question_type": payload.type,
                    "difficulty": payload.difficulty,
                    "count": payload.count,
                }
            )
            parsed = AiQuestionDraftBatch.model_validate_json(_extract_json(raw))
        except Exception:
            return fallback

        return self._merge_generated_questions(
            generated=parsed.questions,
            payload=payload,
            fallback=fallback,
        )

    async def recommend_practice(
        self,
        user: UserProfile,
        wrong_questions: list[dict[str, Any]],
        progress: dict[str, Any],
    ) -> AiRecommendationOut:
        fallback = self._fallback_recommendation(wrong_questions, progress)
        chain = self._build_recommendation_chain()
        if chain is None:
            return fallback

        weakest_subjects = sorted(
            progress.get("subjectProgress", []),
            key=lambda item: item.get("progress", 0),
        )[:3]
        wrong_summary = [
            {
                "title": item.get("title", ""),
                "subjectName": item.get("subjectName", ""),
                "wrongCount": item.get("wrongCount", 0),
            }
            for item in wrong_questions[:5]
        ]

        try:
            raw = await chain.ainvoke(
                {
                    "user_name": user.name,
                    "wrong_questions": wrong_summary,
                    "weakest_subjects": weakest_subjects,
                }
            )
            return AiRecommendationOut.model_validate_json(_extract_json(raw))
        except Exception:
            return fallback

    def _build_generation_chain(self):
        prompt = self._build_generation_prompt()
        llm = self._build_chat_model()
        if prompt is None or llm is None:
            return None
        return prompt | llm | self._str_output_parser()

    def _build_recommendation_chain(self):
        prompt = self._build_recommendation_prompt()
        llm = self._build_chat_model()
        if prompt is None or llm is None:
            return None
        return prompt | llm | self._str_output_parser()

    def _build_generation_prompt(self):
        return self._build_prompt(
            system_message=f"""
你是"登科阁"的命题助手，负责为江苏专转本学生生成可直接入库的题目草稿。

输出规则：
1. 必须严格返回 count 道题。
2. 所有文案使用简体中文。
3. single_choice:
   - 必须提供 4 个选项，id 和 label 分别为 A/B/C/D。
   - answer 只能有 1 个选项。
4. multiple_choice:
   - 必须提供 4 个选项，id 和 label 分别为 A/B/C/D。
   - answer 需要有 2 到 4 个选项。
5. true_false:
   - options 必须为空数组 []。
   - answer 只能是 ["true"] 或 ["false"]。
6. programming 和 math:
   - options 必须为空数组 []。
   - answer 固定为 ["reviewed"]，表示需要人工审核。
7. explanation 要说明答案依据，knowledgePoints 给出 1 到 3 个知识点。
8. title 要短，stem 要完整清晰，难度和题型必须与输入一致。

只输出 JSON，不要 Markdown 代码块，不要额外文字。
JSON 格式必须严格遵循：
{_GENERATION_JSON_SCHEMA}
            """.strip(),
            human_message=(
                "学生：{user_name}\n"
                "科目：{subject}\n"
                "章节：{chapter}\n"
                "题型：{question_type}\n"
                "难度：{difficulty}\n"
                "数量：{count}"
            ),
        )

    def _build_recommendation_prompt(self):
        return self._build_prompt(
            system_message=f"""
你是"登科阁"的学习规划助手，要根据学生的错题与薄弱科目生成一条简短、可执行的练习推荐。

输出规则：
1. title 控制在 18 个汉字以内。
2. description 控制在 60 个汉字以内。
3. 文案要具体，优先指出薄弱方向和建议动作。
4. 不要输出 Markdown，不要使用空泛套话。

只输出 JSON，不要 Markdown 代码块，不要额外文字。
JSON 格式必须严格遵循：
{_RECOMMENDATION_JSON_SCHEMA}
            """.strip(),
            human_message=(
                "学生：{user_name}\n"
                "最近错题：{wrong_questions}\n"
                "薄弱科目：{weakest_subjects}"
            ),
        )

    def _build_chat_model(self):
        if not settings.ai_langchain_enabled:
            return None
        if not settings.ai_api_key:
            return None

        try:
            from langchain_openai import ChatOpenAI
        except ModuleNotFoundError:
            return None

        kwargs: dict[str, Any] = {
            "model": settings.ai_model,
            "api_key": settings.ai_api_key,
            "temperature": settings.ai_temperature,
            "timeout": settings.ai_request_timeout,
            "max_retries": settings.ai_max_retries,
        }
        if settings.ai_base_url:
            kwargs["base_url"] = settings.ai_base_url

        return ChatOpenAI(**kwargs)

    @staticmethod
    def _str_output_parser():
        try:
            from langchain_core.output_parsers import StrOutputParser
        except ModuleNotFoundError:
            return None
        return StrOutputParser()

    def _build_prompt(self, *, system_message: str, human_message: str):
        try:
            from langchain_core.prompts import ChatPromptTemplate
        except ModuleNotFoundError:
            return None

        return ChatPromptTemplate.from_messages(
            [
                ("system", system_message),
                ("human", human_message),
            ]
        )

    def _fallback_questions(self, payload: AiGeneratePayload) -> list[AiQuestionDraft]:
        drafts: list[AiQuestionDraft] = []
        for index in range(payload.count):
            options = self._fallback_options(payload.type)
            answer = self._fallback_answer(payload.type)
            drafts.append(
                AiQuestionDraft(
                    title=f"{payload.subject} AI 生成题 {index + 1}",
                    stem=f"根据 {payload.chapter} 知识点生成的示例题目。",
                    type=payload.type,
                    difficulty=payload.difficulty,
                    options=options,
                    answer=answer,
                    explanation="当前为本地回退结果；配置 LangChain 和模型后会自动切换为真实生成。",
                    knowledgePoints=[payload.chapter],
                )
            )
        return drafts

    def _fallback_recommendation(
        self,
        wrong_questions: list[dict[str, Any]],
        progress: dict[str, Any],
    ) -> AiRecommendationOut:
        if wrong_questions:
            target = max(
                wrong_questions,
                key=lambda item: int(item.get("wrongCount", 0)),
            )
            return AiRecommendationOut(
                title=f"{target.get('subjectName', '薄弱知识点')} 强化题",
                description=(
                    f"优先复盘《{target.get('title', '最近错题')}》，再完成 5 题同类训练。"
                ),
            )

        weakest = min(
            progress.get("subjectProgress", []) or [{"subjectName": "数据库", "progress": 0}],
            key=lambda item: item.get("progress", 0),
        )
        return AiRecommendationOut(
            title=f"{weakest.get('subjectName', '数据库')} 提升计划",
            description="先复习核心概念，再做 10 题梯度练习，稳住正确率。",
        )

    def _merge_generated_questions(
        self,
        *,
        generated: list[AiQuestionDraft],
        payload: AiGeneratePayload,
        fallback: list[AiQuestionDraft],
    ) -> list[AiQuestionDraft]:
        merged: list[AiQuestionDraft] = []
        for index in range(payload.count):
            if index >= len(generated):
                merged.append(fallback[index])
                continue

            normalized = self._normalize_question(generated[index], payload)
            merged.append(normalized or fallback[index])
        return merged

    def _normalize_question(
        self,
        question: AiQuestionDraft,
        payload: AiGeneratePayload,
    ) -> AiQuestionDraft | None:
        data = question.model_dump()
        data["type"] = payload.type
        data["difficulty"] = payload.difficulty

        normalized_options = self._normalize_options(payload.type, data.get("options", []))
        normalized_answer = self._normalize_answer(payload.type, data.get("answer", []))
        if normalized_options is None or normalized_answer is None:
            return None

        data["options"] = normalized_options
        data["answer"] = normalized_answer

        try:
            return AiQuestionDraft.model_validate(data)
        except ValidationError:
            return None

    def _normalize_options(
        self,
        question_type: str,
        options: list[dict[str, Any]] | list[QuestionOption],
    ) -> list[QuestionOption] | None:
        if question_type in {"true_false", "programming", "math"}:
            return []

        if len(options) < 4:
            return None

        normalized: list[QuestionOption] = []
        expected_ids = ["A", "B", "C", "D"]
        for index, raw in enumerate(options[:4]):
            if isinstance(raw, QuestionOption):
                content = raw.content
            else:
                content = str(raw.get("content", "")).strip()
            if not content:
                return None
            normalized.append(
                QuestionOption(
                    id=expected_ids[index],
                    label=expected_ids[index],
                    content=content,
                )
            )
        return normalized

    def _normalize_answer(
        self,
        question_type: str,
        answers: list[Any],
    ) -> list[str] | None:
        if question_type == "true_false":
            if not answers:
                return None
            value = str(answers[0]).strip().lower()
            if value not in {"true", "false"}:
                return None
            return [value]

        if question_type in {"programming", "math"}:
            return ["reviewed"]

        normalized = [str(item).strip().upper() for item in answers if str(item).strip()]
        if question_type == "single_choice":
            if len(normalized) != 1 or normalized[0] not in {"A", "B", "C", "D"}:
                return None
            return normalized

        if question_type == "multiple_choice":
            allowed = {"A", "B", "C", "D"}
            unique = sorted(set(normalized))
            if len(unique) < 2 or any(item not in allowed for item in unique):
                return None
            return unique

        return None

    def _fallback_options(self, question_type: str) -> list[QuestionOption]:
        if question_type in {"true_false", "programming", "math"}:
            return []

        return [
            QuestionOption(id="A", label="A", content="示例选项 A"),
            QuestionOption(id="B", label="B", content="示例选项 B"),
            QuestionOption(id="C", label="C", content="示例选项 C"),
            QuestionOption(id="D", label="D", content="示例选项 D"),
        ]

    def _fallback_answer(self, question_type: str) -> list[str]:
        if question_type == "multiple_choice":
            return ["A", "C"]
        if question_type == "true_false":
            return ["true"]
        if question_type in {"programming", "math"}:
            return ["reviewed"]
        return ["A"]


ai_service = LangChainAiService()
