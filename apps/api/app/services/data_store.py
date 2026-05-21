from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import hashlib
import hmac
import json
from pathlib import Path
import secrets
from typing import Any

import jwt
from fastapi import HTTPException
from sqlalchemy import func, select

from app.core.config import settings
from app.db.models import Base, Chapter, Favorite, PracticeRecord, Question, Subject, User, WrongQuestion
from app.db.session import create_db_engine, create_session_factory, probe_database

_REGISTERED_USERS_FILE = Path(__file__).resolve().parents[2] / "data" / "registered_users.json"


def hash_password(password: str, salt: str | None = None) -> str:
    password_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        password_salt.encode("utf-8"),
        120_000,
    ).hex()
    return f"pbkdf2_sha256${password_salt}${digest}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, salt, expected = password_hash.split("$", 2)
    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    actual = hash_password(password, salt).rsplit("$", 1)[1]
    return hmac.compare_digest(actual, expected)


def _seed_practice_records() -> list[dict[str, Any]]:
    return [
        {"questionId": 1, "correct": True, "subjectId": 1, "graded": True},
        {"questionId": 2, "correct": False, "subjectId": 4, "graded": True},
        {"questionId": 3, "correct": True, "subjectId": 2, "graded": True},
        {"questionId": 5, "correct": False, "subjectId": 1, "graded": False},
    ]


def _seed_wrong_questions() -> list[dict[str, Any]]:
    return [
        {"questionId": 2, "wrongCount": 2, "latestWrongAt": "2026-05-09 21:10"},
    ]


def _seed_favorites() -> list[dict[str, Any]]:
    return [
        {"questionId": 1, "savedAt": "2026-05-05 19:45"},
        {"questionId": 4, "savedAt": "2026-05-08 08:16"},
    ]


def _seed_users() -> list[dict[str, Any]]:
    return [
        {
            "id": 1,
            "name": "张同学",
            "email": "student@denkoge.cn",
            "passwordHash": hash_password("12345678"),
            "role": "student",
        },
        {
            "id": 2,
            "name": "管理员",
            "email": "admin@denkoge.cn",
            "passwordHash": hash_password("12345678"),
            "role": "admin",
        },
        {
            "id": 3,
            "name": "体验账号",
            "email": "demo2026@denkoge.cn",
            "passwordHash": hash_password("Dkg2026!Pass"),
            "role": "student",
        },
    ]


def _load_registered_users() -> list[dict[str, Any]]:
    if not _REGISTERED_USERS_FILE.exists():
        return []

    try:
        raw = json.loads(_REGISTERED_USERS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(raw, list):
        return []

    users: list[dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        if not all(key in item for key in ("id", "name", "email", "passwordHash", "role")):
            continue
        users.append(
            {
                "id": item["id"],
                "name": item["name"],
                "email": item["email"],
                "passwordHash": item["passwordHash"],
                "role": item["role"],
            }
        )
    return users


def _save_registered_users(users: list[dict[str, Any]]) -> None:
    seed_emails = {user["email"] for user in _seed_users()}
    registered_users = [user for user in users if user["email"] not in seed_emails]
    _REGISTERED_USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    _REGISTERED_USERS_FILE.write_text(
        json.dumps(registered_users, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _format_local_timestamp(value: datetime | None) -> str:
    if value is None:
        return ""
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc)
    return value.strftime("%Y-%m-%d %H:%M")


def _parse_seed_timestamp(raw: str) -> datetime:
    return datetime.strptime(raw, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)


@dataclass
class MemoryStore:
    backend_name: str = "memory"

    def __post_init__(self) -> None:
        self.users: list[dict[str, Any]] = _seed_users()
        registered_users = _load_registered_users()
        existing_emails = {user["email"] for user in self.users}
        self.users.extend(user for user in registered_users if user["email"] not in existing_emails)
        self.subjects = [
            {
                "id": 1,
                "name": "高等数学",
                "slug": "gaoshu",
                "intro": "以函数、极限、导数、积分为主线，覆盖专转本高数核心题型。",
                "teacherTip": "先把基础概念题稳定到 85% 以上，再进入综合计算题。",
                "progress": 72,
                "questionCount": 340,
            },
            {
                "id": 2,
                "name": "大学生英语四级",
                "slug": "yingyu",
                "intro": "聚焦词汇、语法、阅读与翻译能力，适配江苏专转本英语复习。",
                "teacherTip": "每天保持单词复现和长难句分析，阅读正确率提升会更快。",
                "progress": 63,
                "questionCount": 280,
            },
            {
                "id": 3,
                "name": "计算机一级",
                "slug": "computer-basic",
                "intro": "覆盖办公自动化、基础网络、操作系统与程序基础。",
                "teacherTip": "刷题时把易错概念打包记忆，能显著提升客观题稳定性。",
                "progress": 81,
                "questionCount": 210,
            },
            {
                "id": 4,
                "name": "江苏专转本计算机类专业课",
                "slug": "major-computer",
                "intro": "包含数据结构、操作系统、数据库与程序设计基础。",
                "teacherTip": "专业课建议按章节连练，做完马上复盘知识点。",
                "progress": 58,
                "questionCount": 420,
            },
            {
                "id": 5,
                "name": "专业综合基础理论",
                "slug": "major-theory",
                "intro": "知识网络跨度大，适合通过错题归因建立系统性理解。",
                "teacherTip": "先做章节题，再进真题，知识体系更稳。",
                "progress": 49,
                "questionCount": 180,
            },
            {
                "id": 6,
                "name": "专业综合操作技能",
                "slug": "major-skill",
                "intro": "覆盖操作题、程序阅读与项目型基础能力训练。",
                "teacherTip": "训练时重点记录步骤错误，不只盯最终结果。",
                "progress": 44,
                "questionCount": 160,
            },
        ]
        self.chapters = [
            {"id": 101, "subjectId": 1, "title": "极限与连续", "summary": "极限运算、无穷小比较与连续性判定。", "progress": 80, "estimatedMinutes": 45},
            {"id": 102, "subjectId": 1, "title": "导数与微分", "summary": "导数定义、求导法则与微分应用。", "progress": 68, "estimatedMinutes": 55},
            {"id": 201, "subjectId": 2, "title": "词汇与语法", "summary": "高频词汇、句法结构与语法辨析。", "progress": 70, "estimatedMinutes": 40},
            {"id": 202, "subjectId": 2, "title": "阅读理解", "summary": "主旨判断、推理题和细节定位。", "progress": 58, "estimatedMinutes": 50},
            {"id": 301, "subjectId": 3, "title": "办公自动化", "summary": "Word、Excel、PowerPoint 高频操作考点。", "progress": 88, "estimatedMinutes": 35},
            {"id": 401, "subjectId": 4, "title": "数据库基础", "summary": "关系模型、SQL 语法与事务基础。", "progress": 61, "estimatedMinutes": 60},
        ]
        self.questions = [
            {
                "id": 1,
                "subjectId": 1,
                "chapterId": 101,
                "title": "极限计算",
                "stem": "求 \\(\\lim_{x \\to 0} \\frac{\\sin x}{x}\\) 的值。",
                "type": "single_choice",
                "source": "past_exam",
                "difficulty": "easy",
                "options": [
                    {"id": "A", "label": "A", "content": "0"},
                    {"id": "B", "label": "B", "content": "1"},
                    {"id": "C", "label": "C", "content": "不存在"},
                    {"id": "D", "label": "D", "content": "-1"},
                ],
                "answer": ["B"],
                "explanation": "这是经典重要极限，结果恒等于 1。",
                "knowledgePoints": ["重要极限", "三角函数"],
                "formula": r"\lim_{x \to 0} \frac{\sin x}{x} = 1",
                "mathSteps": [
                    "识别为高等数学中的重要极限。",
                    "根据标准结论可直接得到结果为 1。",
                ],
            },
            {
                "id": 2,
                "subjectId": 4,
                "chapterId": 401,
                "title": "SQL 查询判断",
                "stem": "下列关于 SELECT 查询的说法，正确的是哪些？",
                "type": "multiple_choice",
                "source": "manual",
                "difficulty": "medium",
                "options": [
                    {"id": "A", "label": "A", "content": "WHERE 用于过滤行"},
                    {"id": "B", "label": "B", "content": "ORDER BY 用于排序"},
                    {"id": "C", "label": "C", "content": "GROUP BY 用于删除重复行"},
                    {"id": "D", "label": "D", "content": "HAVING 可过滤分组结果"},
                ],
                "answer": ["A", "B", "D"],
                "explanation": "GROUP BY 用于分组，不直接删除重复行，去重更常见的是 DISTINCT。",
                "knowledgePoints": ["SQL", "SELECT 查询"],
                "codeSnippet": "SELECT name, score FROM students WHERE score > 80 ORDER BY score DESC;",
            },
            {
                "id": 3,
                "subjectId": 2,
                "chapterId": 201,
                "title": "英语判断题",
                "stem": "句子 'Hardly had he arrived when it started to rain.' 使用了倒装结构。",
                "type": "true_false",
                "source": "manual",
                "difficulty": "easy",
                "options": [],
                "answer": ["true"],
                "explanation": "Hardly 位于句首时，主句需要部分倒装。",
                "knowledgePoints": ["倒装句", "语法"],
            },
            {
                "id": 4,
                "subjectId": 4,
                "chapterId": 401,
                "title": "程序阅读题",
                "stem": "阅读以下 JavaScript 代码，判断最终输出结果。",
                "type": "programming",
                "source": "ai_generated",
                "difficulty": "medium",
                "options": [],
                "answer": ["reviewed"],
                "explanation": "闭包会记住外层变量环境，因此内部函数仍能访问 count。",
                "knowledgePoints": ["闭包", "作用域"],
                "codeSnippet": "function createCounter(){ let count = 0; return () => ++count; }\nconst next = createCounter();\nconsole.log(next());\nconsole.log(next());",
            },
            {
                "id": 5,
                "subjectId": 1,
                "chapterId": 102,
                "title": "导数步骤题",
                "stem": "求函数 y = x^2 e^x 的导数。",
                "type": "math",
                "source": "manual",
                "difficulty": "medium",
                "options": [],
                "answer": ["reviewed"],
                "explanation": "使用乘积求导法则，分别对两个因子求导再相加。",
                "knowledgePoints": ["乘积求导法则", "指数函数"],
                "formula": r"y = x^2 e^x",
                "mathSteps": [
                    r"设 u = x^2, v = e^x。",
                    r"则 u' = 2x, v' = e^x。",
                    r"根据 (uv)' = u'v + uv'，得 y' = 2xe^x + x^2e^x = e^x(x^2 + 2x)。",
                ],
            },
        ]
        self._practice_by_user = {1: _seed_practice_records()}
        self._wrong_by_user = {1: _seed_wrong_questions()}
        self._favorites_by_user = {1: _seed_favorites()}

    def healthcheck(self) -> dict[str, str]:
        return {
            "backend": self.backend_name,
            "database": "not_configured",
        }

    def _practice_list(self, user_id: int) -> list[dict[str, Any]]:
        if user_id not in self._practice_by_user:
            self._practice_by_user[user_id] = []
        return self._practice_by_user[user_id]

    def _wrong_list(self, user_id: int) -> list[dict[str, Any]]:
        if user_id not in self._wrong_by_user:
            self._wrong_by_user[user_id] = []
        return self._wrong_by_user[user_id]

    def _favorites_list(self, user_id: int) -> list[dict[str, Any]]:
        if user_id not in self._favorites_by_user:
            self._favorites_by_user[user_id] = []
        return self._favorites_by_user[user_id]

    def create_token(self, user: dict[str, Any]) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user["id"]),
            "email": user["email"],
            "role": user["role"],
            "name": user["name"],
            "iat": now,
            "exp": now + timedelta(days=settings.jwt_expire_days),
        }
        return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

    def decode_token(self, token: str) -> dict[str, Any]:
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=[settings.jwt_algorithm],
            )
        except jwt.PyJWTError as exc:
            raise HTTPException(status_code=401, detail="无效登录状态") from exc
        return payload

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        normalized_email = email.strip().lower()
        return next((user for user in self.users if user["email"] == normalized_email), None)

    def authenticate(self, email: str, password: str) -> dict[str, Any]:
        user = self.get_user_by_email(email)
        if not user or not verify_password(password, user["passwordHash"]):
            raise HTTPException(status_code=401, detail="邮箱或密码错误")
        return user

    def register(self, name: str, email: str, password: str) -> dict[str, Any]:
        normalized_email = email.strip().lower()
        if self.get_user_by_email(normalized_email):
            raise HTTPException(status_code=400, detail="该邮箱已注册")

        next_id = max((user["id"] for user in self.users), default=0) + 1
        user = {
            "id": next_id,
            "name": name.strip(),
            "email": normalized_email,
            "passwordHash": hash_password(password),
            "role": "student",
        }
        self.users.append(user)
        _save_registered_users(self.users)
        return user

    def get_subjects(self) -> list[dict[str, Any]]:
        return self.subjects

    def get_subject_detail(self, slug: str) -> dict[str, Any]:
        subject = next((item for item in self.subjects if item["slug"] == slug), None)
        if not subject:
            raise HTTPException(status_code=404, detail="科目不存在")
        chapters = [item for item in self.chapters if item["subjectId"] == subject["id"]]
        return {"subject": subject, "chapters": chapters}

    def get_practice_overview(
        self,
        subject_id: int | None = None,
        chapter_id: int | None = None,
        question_id: int | None = None,
        *,
        include_answers: bool = True,
    ) -> dict[str, Any]:
        questions = self.questions
        if question_id is not None:
            questions = [item for item in questions if item["id"] == question_id]
        if subject_id is not None:
            questions = [item for item in questions if item["subjectId"] == subject_id]
        if chapter_id is not None:
            questions = [item for item in questions if item["chapterId"] == chapter_id]
        if not questions:
            raise HTTPException(status_code=404, detail="未找到匹配题目")

        subject = next(
            (item for item in self.subjects if item["id"] == questions[0]["subjectId"]),
            self.subjects[0],
        )
        chapter = next(
            (item for item in self.chapters if item["id"] == questions[0]["chapterId"]),
            self.chapters[0],
        )

        if include_answers:
            out_questions = questions
        else:
            out_questions = [{k: v for k, v in q.items() if k != "answer"} for q in questions]

        return {
            "subjectName": subject["name"],
            "chapterName": chapter["title"],
            "questions": out_questions,
        }

    def get_analysis(self, question_id: int) -> dict[str, Any]:
        question = next((item for item in self.questions if item["id"] == question_id), None)
        if not question:
            raise HTTPException(status_code=404, detail="题目不存在")

        return {
            "questionId": question["id"],
            "correctAnswer": question["answer"],
            "userAnswer": [],
            "isCorrect": False,
            "reviewStatus": (
                "manual_review_required"
                if question["type"] in {"programming", "math"}
                else "auto_graded"
            ),
            "explanation": question["explanation"],
            "knowledgePoints": question["knowledgePoints"],
            "mathSteps": question.get("mathSteps"),
            "codeExplanation": (
                "程序题解释会根据标准答案和代码执行过程生成。"
                if question["type"] == "programming"
                else None
            ),
        }

    def submit_answers(self, user_id: int, answers: list[dict[str, Any]]) -> dict[str, Any]:
        analyses: list[dict[str, Any]] = []
        practice_records = self._practice_list(user_id)
        wrong_questions = self._wrong_list(user_id)

        for payload in answers:
            question = next(
                (item for item in self.questions if item["id"] == payload["questionId"]),
                None,
            )
            if not question:
                continue

            user_answer = payload["answer"]
            requires_manual_review = question["type"] in {"programming", "math"}
            is_correct = (
                False
                if requires_manual_review
                else sorted(user_answer) == sorted(question["answer"])
            )
            review_status = (
                "manual_review_required" if requires_manual_review else "auto_graded"
            )
            analyses.append(
                {
                    "questionId": question["id"],
                    "correctAnswer": question["answer"],
                    "userAnswer": user_answer,
                    "isCorrect": is_correct,
                    "reviewStatus": review_status,
                    "explanation": question["explanation"],
                    "knowledgePoints": question["knowledgePoints"],
                    "mathSteps": question.get("mathSteps"),
                    "codeExplanation": (
                        "程序题重点在于理解闭包、变量生命周期与执行顺序。"
                        if question["type"] == "programming"
                        else None
                    ),
                }
            )
            existing_record = next(
                (item for item in practice_records if item["questionId"] == question["id"]),
                None,
            )
            was_already_wrong = (
                existing_record is not None
                and existing_record.get("graded", True)
                and existing_record["correct"] is False
            )
            next_record = {
                "questionId": question["id"],
                "correct": is_correct,
                "subjectId": question["subjectId"],
                "graded": not requires_manual_review,
            }

            if existing_record:
                existing_record.update(next_record)
            else:
                practice_records.append(next_record)

            if not requires_manual_review and not is_correct:
                wrong = next(
                    (item for item in wrong_questions if item["questionId"] == question["id"]),
                    None,
                )
                if wrong:
                    if not was_already_wrong:
                        wrong["wrongCount"] += 1
                    wrong["latestWrongAt"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                else:
                    wrong_questions.append(
                        {
                            "questionId": question["id"],
                            "wrongCount": 1,
                            "latestWrongAt": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        }
                    )

        return {"analyses": analyses}

    def dashboard_overview(self, user_id: int) -> dict[str, Any]:
        practice_records = self._practice_list(user_id)
        answered = len(practice_records)
        graded_records = [
            item for item in practice_records if item.get("graded", True)
        ]
        correct = len([item for item in graded_records if item["correct"]])
        accuracy = (
            round(correct / len(graded_records) * 100, 1)
            if graded_records
            else 0.0
        )
        exam_date = date.fromisoformat(settings.exam_date)
        days = (exam_date - date.today()).days
        return {
            "countdownLabel": f"距离 {settings.exam_name} 还有 {days} 天",
            "countdownDays": days,
            "todayTasks": [
                "完成高等数学导数专题 8 题",
                "复习错题本中的 SQL 查询题",
                "完成英语长难句精读 2 篇",
            ],
            "totalPracticeCount": answered,
            "accuracy": accuracy,
            "recentStudyMinutes": 126,
            "aiRecommendationTitle": "AI 推荐：薄弱知识点强化",
            "aiRecommendationDescription": "系统发现你在数据库筛选条件和高数导数应用题上错误率偏高，建议优先完成 10 题强化练习。",
            "subjectProgress": [
                {
                    "subjectId": item["id"],
                    "subjectName": item["name"],
                    "progress": item["progress"],
                }
                for item in self.subjects
            ],
            "quickLinks": [
                {"label": "高数", "slug": "gaoshu"},
                {"label": "英语", "slug": "yingyu"},
                {"label": "计算机一级", "slug": "computer-basic"},
                {"label": "专业课", "slug": "major-computer"},
            ],
        }

    def progress_stats(self, user_id: int) -> dict[str, Any]:
        practice_records = self._practice_list(user_id)
        total_answered = len(practice_records)
        graded_records = [
            item for item in practice_records if item.get("graded", True)
        ]
        total_correct = len([item for item in graded_records if item["correct"]])
        total_wrong = len(graded_records) - total_correct
        accuracy = (
            round(total_correct / len(graded_records) * 100, 1)
            if graded_records
            else 0.0
        )
        return {
            "totalAnswered": total_answered,
            "totalCorrect": total_correct,
            "totalWrong": total_wrong,
            "accuracy": accuracy,
            "recentStudyTime": "2026-05-10 09:20",
            "subjectProgress": [
                {
                    "subjectName": subject["name"],
                    "progress": subject["progress"],
                    "completedChapters": len(
                        [
                            chapter
                            for chapter in self.chapters
                            if chapter["subjectId"] == subject["id"] and chapter["progress"] >= 60
                        ]
                    ),
                    "totalChapters": len(
                        [chapter for chapter in self.chapters if chapter["subjectId"] == subject["id"]]
                    )
                    or 1,
                }
                for subject in self.subjects
            ],
        }

    def get_wrong_questions(self, user_id: int) -> list[dict[str, Any]]:
        output = []
        for item in self._wrong_list(user_id):
            question = next((q for q in self.questions if q["id"] == item["questionId"]), None)
            if question is None:
                continue
            subject = next((s for s in self.subjects if s["id"] == question["subjectId"]), None)
            if subject is None:
                continue
            output.append(
                {
                    "questionId": question["id"],
                    "title": question["title"],
                    "subjectName": subject["name"],
                    "wrongCount": item["wrongCount"],
                    "latestWrongAt": item["latestWrongAt"],
                }
            )
        return output

    def get_favorites(self, user_id: int) -> list[dict[str, Any]]:
        output = []
        for item in self._favorites_list(user_id):
            question = next((q for q in self.questions if q["id"] == item["questionId"]), None)
            if question is None:
                continue
            subject = next((s for s in self.subjects if s["id"] == question["subjectId"]), None)
            if subject is None:
                continue
            output.append(
                {
                    "questionId": question["id"],
                    "title": question["title"],
                    "subjectName": subject["name"],
                    "savedAt": item["savedAt"],
                }
            )
        return output

    def exam_config(self) -> dict[str, Any]:
        return {
            "examName": settings.exam_name,
            "examDate": settings.exam_date,
            "countdownEnabled": True,
            "countdownCopy": "距离目标考试越来越近，今天也要稳稳推进一小步。",
        }

    def aggregate_accuracy(self) -> float:
        total_correct = 0
        total_graded = 0
        for uid in self._practice_by_user:
            graded = [
                item
                for item in self._practice_by_user[uid]
                if item.get("graded", True)
            ]
            total_correct += sum(1 for item in graded if item["correct"])
            total_graded += len(graded)
        if not total_graded:
            return 0.0
        return round(total_correct / total_graded * 100, 1)

    def admin_overview(self) -> dict[str, Any]:
        accuracy = self.aggregate_accuracy()
        return {
            "totalUsers": len(self.users),
            "activeUsersToday": len(self._practice_by_user),
            "totalQuestions": len(self.questions),
            "totalPastPapers": sum(
                1 for q in self.questions if q.get("source") == "past_exam"
            ),
            "pendingAiReviews": sum(
                1 for q in self.questions if q.get("source") == "ai_generated"
            ),
            "averageAccuracy": accuracy,
        }

    def ai_generate(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {
                "title": f"{payload['subject']} AI 生成题 {index + 1}",
                "stem": f"根据 {payload['chapter']} 知识点生成的示例题目。",
                "type": payload["type"],
                "difficulty": payload["difficulty"],
                "options": [
                    {"id": "A", "label": "A", "content": "示例选项 A"},
                    {"id": "B", "label": "B", "content": "示例选项 B"},
                ],
                "answer": ["A"],
                "explanation": "这是 AI 适配层返回的演示数据，后续可接真实模型。",
                "knowledgePoints": [payload["chapter"]],
            }
            for index in range(payload["count"])
        ]


class PostgresStore:
    backend_name = "postgresql"

    def __init__(self) -> None:
        self.engine = create_db_engine()
        self.session_factory = create_session_factory(self.engine)
        if settings.db_auto_init:
            Base.metadata.create_all(self.engine)
        probe_database(self.engine)
        if settings.db_seed_sample_data:
            self._seed_if_empty()

    def healthcheck(self) -> dict[str, str]:
        probe_database(self.engine)
        return {
            "backend": self.backend_name,
            "database": "up",
        }

    @property
    def users(self) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            rows = session.execute(select(User).order_by(User.id)).scalars().all()
            return [self._user_to_dict(row) for row in rows]

    @property
    def chapters(self) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            rows = session.execute(select(Chapter).order_by(Chapter.id)).scalars().all()
            return [self._chapter_to_dict(row) for row in rows]

    @property
    def questions(self) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            rows = session.execute(select(Question).order_by(Question.id)).scalars().all()
            return [self._question_to_dict(row) for row in rows]

    def _seed_if_empty(self) -> None:
        with self.session_factory.begin() as session:
            existing_users = session.scalar(select(func.count()).select_from(User))
            seed = MemoryStore()

            existing_emails = set(session.execute(select(User.email)).scalars().all())
            missing_users = [
                item
                for item in seed.users
                if item["email"] not in existing_emails
            ]

            if missing_users:
                session.add_all(
                    [
                        User(
                            id=item["id"],
                            name=item["name"],
                            email=item["email"],
                            password_hash=item["passwordHash"],
                            role=item["role"],
                        )
                        for item in missing_users
                    ]
                )

            if existing_users and existing_users > 0:
                return

            session.add_all(
                [
                    Subject(
                        id=item["id"],
                        name=item["name"],
                        slug=item["slug"],
                        intro=item["intro"],
                        teacher_tip=item["teacherTip"],
                        progress=item["progress"],
                        question_count=item["questionCount"],
                    )
                    for item in seed.subjects
                ]
            )
            session.add_all(
                [
                    Chapter(
                        id=item["id"],
                        subject_id=item["subjectId"],
                        title=item["title"],
                        summary=item["summary"],
                        progress=item["progress"],
                        estimated_minutes=item["estimatedMinutes"],
                    )
                    for item in seed.chapters
                ]
            )
            session.add_all(
                [
                    Question(
                        id=item["id"],
                        subject_id=item["subjectId"],
                        chapter_id=item["chapterId"],
                        title=item["title"],
                        stem=item["stem"],
                        type=item["type"],
                        source=item["source"],
                        difficulty=item["difficulty"],
                        options=item["options"],
                        answer=item["answer"],
                        explanation=item["explanation"],
                        knowledge_points=item["knowledgePoints"],
                        code_snippet=item.get("codeSnippet"),
                        formula=item.get("formula"),
                        math_steps=item.get("mathSteps"),
                    )
                    for item in seed.questions
                ]
            )
            session.add_all(
                [
                    PracticeRecord(
                        user_id=1,
                        question_id=item["questionId"],
                        correct=item["correct"],
                        subject_id=item["subjectId"],
                        graded=item["graded"],
                    )
                    for item in _seed_practice_records()
                ]
            )
            session.add_all(
                [
                    WrongQuestion(
                        user_id=1,
                        question_id=item["questionId"],
                        wrong_count=item["wrongCount"],
                        latest_wrong_at=_parse_seed_timestamp(item["latestWrongAt"]),
                    )
                    for item in _seed_wrong_questions()
                ]
            )
            session.add_all(
                [
                    Favorite(
                        user_id=1,
                        question_id=item["questionId"],
                        saved_at=_parse_seed_timestamp(item["savedAt"]),
                    )
                    for item in _seed_favorites()
                ]
            )

    def _user_to_dict(self, user: User) -> dict[str, Any]:
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "passwordHash": user.password_hash,
            "role": user.role,
        }

    def _subject_to_dict(self, subject: Subject) -> dict[str, Any]:
        return {
            "id": subject.id,
            "name": subject.name,
            "slug": subject.slug,
            "intro": subject.intro,
            "teacherTip": subject.teacher_tip,
            "progress": subject.progress,
            "questionCount": subject.question_count,
        }

    def _chapter_to_dict(self, chapter: Chapter) -> dict[str, Any]:
        return {
            "id": chapter.id,
            "subjectId": chapter.subject_id,
            "title": chapter.title,
            "summary": chapter.summary,
            "progress": chapter.progress,
            "estimatedMinutes": chapter.estimated_minutes,
        }

    def _question_to_dict(self, question: Question) -> dict[str, Any]:
        return {
            "id": question.id,
            "subjectId": question.subject_id,
            "chapterId": question.chapter_id,
            "title": question.title,
            "stem": question.stem,
            "type": question.type,
            "source": question.source,
            "difficulty": question.difficulty,
            "options": question.options or [],
            "answer": question.answer or [],
            "explanation": question.explanation,
            "knowledgePoints": question.knowledge_points or [],
            "codeSnippet": question.code_snippet,
            "formula": question.formula,
            "mathSteps": question.math_steps,
        }

    def _progress_subject_rows(self) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            rows = session.execute(select(Subject).order_by(Subject.id)).scalars().all()
            return [self._subject_to_dict(row) for row in rows]

    def create_token(self, user: dict[str, Any]) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user["id"]),
            "email": user["email"],
            "role": user["role"],
            "name": user["name"],
            "iat": now,
            "exp": now + timedelta(days=settings.jwt_expire_days),
        }
        return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

    def decode_token(self, token: str) -> dict[str, Any]:
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=[settings.jwt_algorithm],
            )
        except jwt.PyJWTError as exc:
            raise HTTPException(status_code=401, detail="无效登录状态") from exc
        return payload

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        normalized_email = email.strip().lower()
        with self.session_factory() as session:
            row = session.execute(
                select(User).where(User.email == normalized_email)
            ).scalar_one_or_none()
            if row is None:
                return None
            return self._user_to_dict(row)

    def authenticate(self, email: str, password: str) -> dict[str, Any]:
        normalized_email = email.strip().lower()
        with self.session_factory() as session:
            row = session.execute(
                select(User).where(User.email == normalized_email)
            ).scalar_one_or_none()
            if row is None or not verify_password(password, row.password_hash):
                raise HTTPException(status_code=401, detail="邮箱或密码错误")
            return self._user_to_dict(row)

    def register(self, name: str, email: str, password: str) -> dict[str, Any]:
        normalized_email = email.strip().lower()
        with self.session_factory.begin() as session:
            exists = session.execute(
                select(User).where(User.email == normalized_email)
            ).scalar_one_or_none()
            if exists is not None:
                raise HTTPException(status_code=400, detail="该邮箱已注册")

            row = User(
                name=name.strip(),
                email=normalized_email,
                password_hash=hash_password(password),
                role="student",
            )
            session.add(row)
            session.flush()
            return self._user_to_dict(row)

    def get_subjects(self) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            rows = session.execute(select(Subject).order_by(Subject.id)).scalars().all()
            return [self._subject_to_dict(row) for row in rows]

    def get_subject_detail(self, slug: str) -> dict[str, Any]:
        with self.session_factory() as session:
            subject = session.execute(
                select(Subject).where(Subject.slug == slug)
            ).scalar_one_or_none()
            if subject is None:
                raise HTTPException(status_code=404, detail="科目不存在")
            chapters = session.execute(
                select(Chapter).where(Chapter.subject_id == subject.id).order_by(Chapter.id)
            ).scalars().all()
            return {
                "subject": self._subject_to_dict(subject),
                "chapters": [self._chapter_to_dict(item) for item in chapters],
            }

    def get_practice_overview(
        self,
        subject_id: int | None = None,
        chapter_id: int | None = None,
        question_id: int | None = None,
        *,
        include_answers: bool = True,
    ) -> dict[str, Any]:
        with self.session_factory() as session:
            query = select(Question).order_by(Question.id)
            if question_id is not None:
                query = query.where(Question.id == question_id)
            if subject_id is not None:
                query = query.where(Question.subject_id == subject_id)
            if chapter_id is not None:
                query = query.where(Question.chapter_id == chapter_id)

            questions = session.execute(query).scalars().all()
            if not questions:
                raise HTTPException(status_code=404, detail="未找到匹配题目")

            subject = session.get(Subject, questions[0].subject_id)
            chapter = session.get(Chapter, questions[0].chapter_id)
            if subject is None or chapter is None:
                raise HTTPException(status_code=404, detail="题目关联数据缺失")

            out_questions = [self._question_to_dict(item) for item in questions]
            if not include_answers:
                out_questions = [
                    {key: value for key, value in item.items() if key != "answer"}
                    for item in out_questions
                ]

            return {
                "subjectName": subject.name,
                "chapterName": chapter.title,
                "questions": out_questions,
            }

    def get_analysis(self, question_id: int) -> dict[str, Any]:
        with self.session_factory() as session:
            question = session.get(Question, question_id)
            if question is None:
                raise HTTPException(status_code=404, detail="题目不存在")

            question_data = self._question_to_dict(question)
            return {
                "questionId": question_data["id"],
                "correctAnswer": question_data["answer"],
                "userAnswer": [],
                "isCorrect": False,
                "reviewStatus": (
                    "manual_review_required"
                    if question_data["type"] in {"programming", "math"}
                    else "auto_graded"
                ),
                "explanation": question_data["explanation"],
                "knowledgePoints": question_data["knowledgePoints"],
                "mathSteps": question_data.get("mathSteps"),
                "codeExplanation": (
                    "程序题解释会根据标准答案和代码执行过程生成。"
                    if question_data["type"] == "programming"
                    else None
                ),
            }

    def submit_answers(self, user_id: int, answers: list[dict[str, Any]]) -> dict[str, Any]:
        analyses: list[dict[str, Any]] = []
        now = datetime.now(timezone.utc)
        with self.session_factory.begin() as session:
            for payload in answers:
                question = session.get(Question, payload["questionId"])
                if question is None:
                    continue

                question_data = self._question_to_dict(question)
                user_answer = payload["answer"]
                requires_manual_review = question.type in {"programming", "math"}
                is_correct = (
                    False
                    if requires_manual_review
                    else sorted(user_answer) == sorted(question_data["answer"])
                )
                review_status = (
                    "manual_review_required" if requires_manual_review else "auto_graded"
                )
                analyses.append(
                    {
                        "questionId": question.id,
                        "correctAnswer": question_data["answer"],
                        "userAnswer": user_answer,
                        "isCorrect": is_correct,
                        "reviewStatus": review_status,
                        "explanation": question.explanation,
                        "knowledgePoints": question_data["knowledgePoints"],
                        "mathSteps": question_data.get("mathSteps"),
                        "codeExplanation": (
                            "程序题重点在于理解闭包、变量生命周期与执行顺序。"
                            if question.type == "programming"
                            else None
                        ),
                    }
                )

                existing_record = session.execute(
                    select(PracticeRecord).where(
                        PracticeRecord.user_id == user_id,
                        PracticeRecord.question_id == question.id,
                    )
                ).scalar_one_or_none()

                was_already_wrong = (
                    existing_record is not None
                    and existing_record.graded
                    and existing_record.correct is False
                )

                if existing_record is None:
                    existing_record = PracticeRecord(
                        user_id=user_id,
                        question_id=question.id,
                        subject_id=question.subject_id,
                        correct=is_correct,
                        graded=not requires_manual_review,
                        answered_at=now,
                    )
                    session.add(existing_record)
                else:
                    existing_record.correct = is_correct
                    existing_record.subject_id = question.subject_id
                    existing_record.graded = not requires_manual_review
                    existing_record.answered_at = now

                if not requires_manual_review and not is_correct:
                    wrong = session.execute(
                        select(WrongQuestion).where(
                            WrongQuestion.user_id == user_id,
                            WrongQuestion.question_id == question.id,
                        )
                    ).scalar_one_or_none()

                    if wrong is None:
                        session.add(
                            WrongQuestion(
                                user_id=user_id,
                                question_id=question.id,
                                wrong_count=1,
                                latest_wrong_at=now,
                            )
                        )
                    else:
                        if not was_already_wrong:
                            wrong.wrong_count += 1
                        wrong.latest_wrong_at = now

        return {"analyses": analyses}

    def dashboard_overview(self, user_id: int) -> dict[str, Any]:
        with self.session_factory() as session:
            answered = session.scalar(
                select(func.count()).select_from(PracticeRecord).where(PracticeRecord.user_id == user_id)
            ) or 0
            graded = session.execute(
                select(PracticeRecord).where(
                    PracticeRecord.user_id == user_id,
                    PracticeRecord.graded.is_(True),
                )
            ).scalars().all()
            correct = sum(1 for item in graded if item.correct)
            accuracy = round(correct / len(graded) * 100, 1) if graded else 0.0
            subjects = session.execute(select(Subject).order_by(Subject.id)).scalars().all()

        exam_date = date.fromisoformat(settings.exam_date)
        days = (exam_date - date.today()).days
        return {
            "countdownLabel": f"距离 {settings.exam_name} 还有 {days} 天",
            "countdownDays": days,
            "todayTasks": [
                "完成高等数学导数专题 8 题",
                "复习错题本中的 SQL 查询题",
                "完成英语长难句精读 2 篇",
            ],
            "totalPracticeCount": answered,
            "accuracy": accuracy,
            "recentStudyMinutes": 126,
            "aiRecommendationTitle": "AI 推荐：薄弱知识点强化",
            "aiRecommendationDescription": "系统发现你在数据库筛选条件和高数导数应用题上错误率偏高，建议优先完成 10 题强化练习。",
            "subjectProgress": [
                {
                    "subjectId": item.id,
                    "subjectName": item.name,
                    "progress": item.progress,
                }
                for item in subjects
            ],
            "quickLinks": [
                {"label": "高数", "slug": "gaoshu"},
                {"label": "英语", "slug": "yingyu"},
                {"label": "计算机一级", "slug": "computer-basic"},
                {"label": "专业课", "slug": "major-computer"},
            ],
        }

    def progress_stats(self, user_id: int) -> dict[str, Any]:
        with self.session_factory() as session:
            answered = session.scalar(
                select(func.count()).select_from(PracticeRecord).where(PracticeRecord.user_id == user_id)
            ) or 0
            graded = session.execute(
                select(PracticeRecord).where(
                    PracticeRecord.user_id == user_id,
                    PracticeRecord.graded.is_(True),
                )
            ).scalars().all()
            total_correct = sum(1 for item in graded if item.correct)
            total_wrong = len(graded) - total_correct
            accuracy = round(total_correct / len(graded) * 100, 1) if graded else 0.0
            subjects = session.execute(select(Subject).order_by(Subject.id)).scalars().all()
            chapters = session.execute(select(Chapter).order_by(Chapter.id)).scalars().all()

        return {
            "totalAnswered": answered,
            "totalCorrect": total_correct,
            "totalWrong": total_wrong,
            "accuracy": accuracy,
            "recentStudyTime": "2026-05-10 09:20",
            "subjectProgress": [
                {
                    "subjectName": subject.name,
                    "progress": subject.progress,
                    "completedChapters": len(
                        [
                            chapter
                            for chapter in chapters
                            if chapter.subject_id == subject.id and chapter.progress >= 60
                        ]
                    ),
                    "totalChapters": len(
                        [chapter for chapter in chapters if chapter.subject_id == subject.id]
                    )
                    or 1,
                }
                for subject in subjects
            ],
        }

    def get_wrong_questions(self, user_id: int) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            wrongs = session.execute(
                select(WrongQuestion).where(WrongQuestion.user_id == user_id).order_by(WrongQuestion.id)
            ).scalars().all()

            output: list[dict[str, Any]] = []
            for item in wrongs:
                question = session.get(Question, item.question_id)
                if question is None:
                    continue
                subject = session.get(Subject, question.subject_id)
                if subject is None:
                    continue
                output.append(
                    {
                        "questionId": question.id,
                        "title": question.title,
                        "subjectName": subject.name,
                        "wrongCount": item.wrong_count,
                        "latestWrongAt": _format_local_timestamp(item.latest_wrong_at),
                    }
                )
            return output

    def get_favorites(self, user_id: int) -> list[dict[str, Any]]:
        with self.session_factory() as session:
            favorites = session.execute(
                select(Favorite).where(Favorite.user_id == user_id).order_by(Favorite.id)
            ).scalars().all()

            output: list[dict[str, Any]] = []
            for item in favorites:
                question = session.get(Question, item.question_id)
                if question is None:
                    continue
                subject = session.get(Subject, question.subject_id)
                if subject is None:
                    continue
                output.append(
                    {
                        "questionId": question.id,
                        "title": question.title,
                        "subjectName": subject.name,
                        "savedAt": _format_local_timestamp(item.saved_at),
                    }
                )
            return output

    def exam_config(self) -> dict[str, Any]:
        return {
            "examName": settings.exam_name,
            "examDate": settings.exam_date,
            "countdownEnabled": True,
            "countdownCopy": "距离目标考试越来越近，今天也要稳稳推进一小步。",
        }

    def aggregate_accuracy(self) -> float:
        with self.session_factory() as session:
            graded = session.execute(
                select(PracticeRecord).where(PracticeRecord.graded.is_(True))
            ).scalars().all()
            if not graded:
                return 0.0
            total_correct = sum(1 for item in graded if item.correct)
            return round(total_correct / len(graded) * 100, 1)

    def admin_overview(self) -> dict[str, Any]:
        with self.session_factory() as session:
            total_users = session.scalar(select(func.count()).select_from(User)) or 0
            total_questions = session.scalar(select(func.count()).select_from(Question)) or 0
            total_past_papers = session.scalar(
                select(func.count()).select_from(Question).where(Question.source == "past_exam")
            ) or 0
            pending_reviews = session.scalar(
                select(func.count()).select_from(Question).where(Question.source == "ai_generated")
            ) or 0
        return {
            "totalUsers": total_users,
            "activeUsersToday": total_users,
            "totalQuestions": total_questions,
            "totalPastPapers": total_past_papers,
            "pendingAiReviews": pending_reviews,
            "averageAccuracy": self.aggregate_accuracy(),
        }

    def ai_generate(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {
                "title": f"{payload['subject']} AI 生成题 {index + 1}",
                "stem": f"根据 {payload['chapter']} 知识点生成的示例题目。",
                "type": payload["type"],
                "difficulty": payload["difficulty"],
                "options": [
                    {"id": "A", "label": "A", "content": "示例选项 A"},
                    {"id": "B", "label": "B", "content": "示例选项 B"},
                ],
                "answer": ["A"],
                "explanation": "这是 AI 适配层返回的演示数据，后续可接真实模型。",
                "knowledgePoints": [payload["chapter"]],
            }
            for index in range(payload["count"])
        ]


def create_store() -> MemoryStore | PostgresStore:
    if settings.database_url:
        return PostgresStore()
    return MemoryStore()


store = create_store()
