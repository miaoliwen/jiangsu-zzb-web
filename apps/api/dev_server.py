from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse


ALLOWED_ORIGINS = {"http://127.0.0.1:3000", "http://localhost:3000"}


class AppError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


@dataclass
class MockStore:
    def __post_init__(self) -> None:
        self.exam_name = "2027 江苏专转本考试"
        self.exam_date = "2027-03-20"
        self.users: list[dict[str, Any]] = [
            {
                "id": 1,
                "name": "张同学",
                "email": "student@denkoge.cn",
                "password": "12345678",
                "role": "student",
            },
            {
                "id": 2,
                "name": "管理员",
                "email": "admin@denkoge.cn",
                "password": "12345678",
                "role": "admin",
            },
        ]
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
                "codeSnippet": "function createCounter(){ let count = 0; return () => ++count; }\\nconst next = createCounter();\\nconsole.log(next());\\nconsole.log(next());",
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
                    r"根据 (uv)' = u'v + uv'，得 y' = e^x(x^2 + 2x)。",
                ],
            },
        ]
        self.practice_records = [
            {"questionId": 1, "correct": True, "subjectId": 1},
            {"questionId": 2, "correct": False, "subjectId": 4},
            {"questionId": 3, "correct": True, "subjectId": 2},
            {"questionId": 5, "correct": False, "subjectId": 1},
        ]
        self.wrong_questions = [
            {"questionId": 2, "wrongCount": 2, "latestWrongAt": "2026-05-09 21:10"},
            {"questionId": 5, "wrongCount": 1, "latestWrongAt": "2026-05-10 09:20"},
        ]
        self.favorites = [
            {"questionId": 1, "savedAt": "2026-05-05 19:45"},
            {"questionId": 4, "savedAt": "2026-05-08 08:16"},
        ]

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        return next((user for user in self.users if user["email"] == email), None)

    def authenticate(self, email: str, password: str) -> dict[str, Any]:
        user = self.get_user_by_email(email)
        if not user or user["password"] != password:
            raise AppError(401, "邮箱或密码错误")
        return user

    def register(self, name: str, email: str, password: str) -> dict[str, Any]:
        if self.get_user_by_email(email):
            raise AppError(400, "该邮箱已注册")
        user = {
            "id": len(self.users) + 1,
            "name": name,
            "email": email,
            "password": password,
            "role": "student",
        }
        self.users.append(user)
        return user

    def user_profile(self, user: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in user.items() if k != "password"}

    def get_subject_detail(self, slug: str) -> dict[str, Any]:
        subject = next((item for item in self.subjects if item["slug"] == slug), None)
        if not subject:
            raise AppError(404, "科目不存在")
        chapters = [item for item in self.chapters if item["subjectId"] == subject["id"]]
        return {"subject": subject, "chapters": chapters}

    def get_practice_overview(
        self, subject_id: int | None = None, chapter_id: int | None = None, question_id: int | None = None
    ) -> dict[str, Any]:
        questions = self.questions
        if question_id is not None:
            questions = [item for item in questions if item["id"] == question_id]
        if subject_id is not None:
            questions = [item for item in questions if item["subjectId"] == subject_id]
        if chapter_id is not None:
            questions = [item for item in questions if item["chapterId"] == chapter_id]
        if not questions:
            raise ValueError("未找到匹配题目")
        subject = next((item for item in self.subjects if item["id"] == questions[0]["subjectId"]), self.subjects[0])
        chapter = next((item for item in self.chapters if item["id"] == questions[0]["chapterId"]), self.chapters[0])
        return {"subjectName": subject["name"], "chapterName": chapter["title"], "questions": questions}

    def get_analysis(self, question_id: int) -> dict[str, Any]:
        question = next((item for item in self.questions if item["id"] == question_id), None)
        if not question:
            raise AppError(404, "题目不存在")
        return {
            "questionId": question["id"],
            "correctAnswer": question["answer"],
            "userAnswer": [],
            "isCorrect": False,
            "explanation": question["explanation"],
            "knowledgePoints": question["knowledgePoints"],
            "mathSteps": question.get("mathSteps"),
            "codeExplanation": (
                "程序题解释会根据标准答案和代码执行过程生成。"
                if question["type"] == "programming"
                else None
            ),
        }

    def submit_answers(self, answers: list[dict[str, Any]]) -> dict[str, Any]:
        analyses = []
        for payload in answers:
            question = next((item for item in self.questions if item["id"] == payload["questionId"]), None)
            if not question:
                continue
            user_answer = payload["answer"]
            is_correct = sorted(user_answer) == sorted(question["answer"])
            analyses.append(
                {
                    "questionId": question["id"],
                    "correctAnswer": question["answer"],
                    "userAnswer": user_answer,
                    "isCorrect": is_correct,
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
        return {"analyses": analyses}

    def dashboard_overview(self) -> dict[str, Any]:
        answered = len(self.practice_records)
        correct = len([item for item in self.practice_records if item["correct"]])
        accuracy = round(correct / answered * 100, 1) if answered else 0.0
        exam_date = date.fromisoformat(self.exam_date)
        days = (exam_date - date.today()).days
        return {
            "countdownLabel": f"距离 {self.exam_name} 还有 {days} 天",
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
                {"subjectId": item["id"], "subjectName": item["name"], "progress": item["progress"]}
                for item in self.subjects
            ],
            "quickLinks": [
                {"label": "高数", "slug": "gaoshu"},
                {"label": "英语", "slug": "yingyu"},
                {"label": "计算机一级", "slug": "computer-basic"},
                {"label": "专业课", "slug": "major-computer"},
            ],
        }

    def progress_stats(self) -> dict[str, Any]:
        total_answered = len(self.practice_records)
        total_correct = len([item for item in self.practice_records if item["correct"]])
        total_wrong = total_answered - total_correct
        accuracy = round(total_correct / total_answered * 100, 1) if total_answered else 0.0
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
                    "totalChapters": len([chapter for chapter in self.chapters if chapter["subjectId"] == subject["id"]]) or 1,
                }
                for subject in self.subjects
            ],
        }

    def wrong_question_items(self) -> list[dict[str, Any]]:
        output = []
        for item in self.wrong_questions:
            question = next(q for q in self.questions if q["id"] == item["questionId"])
            subject = next(s for s in self.subjects if s["id"] == question["subjectId"])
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

    def favorite_items(self) -> list[dict[str, Any]]:
        output = []
        for item in self.favorites:
            question = next(q for q in self.questions if q["id"] == item["questionId"])
            subject = next(s for s in self.subjects if s["id"] == question["subjectId"])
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
            "examName": self.exam_name,
            "examDate": self.exam_date,
            "countdownEnabled": True,
            "countdownCopy": "距离目标考试越来越近，今天也要稳稳推进一小步。",
        }

    def admin_overview(self) -> dict[str, Any]:
        return {
            "totalUsers": len(self.users),
            "activeUsersToday": 18,
            "totalQuestions": len(self.questions),
            "totalPastPapers": 12,
            "pendingAiReviews": 6,
            "averageAccuracy": self.progress_stats()["accuracy"],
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
            for index in range(payload.get("count", 1))
        ]


store = MockStore()


def json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length) if length else b"{}"
    return json.loads(raw.decode("utf-8") or "{}")


def cookies(handler: BaseHTTPRequestHandler) -> dict[str, str]:
    cookie_header = handler.headers.get("Cookie")
    if not cookie_header:
        return {}
    jar = SimpleCookie()
    jar.load(cookie_header)
    return {key: morsel.value for key, morsel in jar.items()}


class DevHandler(BaseHTTPRequestHandler):
    server_version = "DenkogeDevServer/0.1"

    def end_headers(self) -> None:
        origin = self.headers.get("Origin")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def do_GET(self) -> None:
        self.dispatch("GET")

    def do_POST(self) -> None:
        self.dispatch("POST")

    def dispatch(self, method: str) -> None:
        try:
            payload = self.route(method)
            if payload is None:
                return
            self.send_json(200, payload)
        except AppError as error:
            self.send_json(error.status, {"detail": error.detail})
        except Exception as error:  # noqa: BLE001
            self.send_json(500, {"detail": str(error)})

    def route(self, method: str) -> dict[str, Any] | list[dict[str, Any]] | None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        path = parsed.path

        if method == "GET" and path == "/health":
            return {"status": "ok"}

        if method == "POST" and path == "/auth/login":
            body = json_body(self)
            user = store.authenticate(body.get("email", ""), body.get("password", ""))
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Set-Cookie", f"dg_role={user['role']}; Path=/; SameSite=Lax")
            self.send_header("Set-Cookie", f"dg_email={user['email']}; Path=/; SameSite=Lax")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "token": f"mock-token-{user['id']}",
                        "user": store.user_profile(user),
                        "sessionStatus": "active",
                    }
                ).encode("utf-8")
            )
            return None

        if method == "POST" and path == "/auth/register":
            body = json_body(self)
            user = store.register(body.get("name", ""), body.get("email", ""), body.get("password", ""))
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Set-Cookie", f"dg_role={user['role']}; Path=/; SameSite=Lax")
            self.send_header("Set-Cookie", f"dg_email={user['email']}; Path=/; SameSite=Lax")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "token": f"mock-token-{user['id']}",
                        "user": store.user_profile(user),
                        "sessionStatus": "active",
                    }
                ).encode("utf-8")
            )
            return None

        if method == "GET" and path == "/auth/me":
            email = cookies(self).get("dg_email")
            user = store.get_user_by_email(email or "")
            if not user:
                raise AppError(401, "未登录")
            return store.user_profile(user)

        if method == "POST" and path == "/auth/logout":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Set-Cookie", "dg_role=; Path=/; Max-Age=0; SameSite=Lax")
            self.send_header("Set-Cookie", "dg_email=; Path=/; Max-Age=0; SameSite=Lax")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode("utf-8"))
            return None

        if method == "GET" and path == "/subjects":
            return store.subjects

        if method == "GET" and path.startswith("/subjects/"):
            return store.get_subject_detail(path.split("/")[-1])

        if method == "GET" and path == "/questions":
            subject_id = int(query["subject"][0]) if query.get("subject") else None
            chapter_id = int(query["chapter"][0]) if query.get("chapter") else None
            question_id = int(query["question"][0]) if query.get("question") else None
            return store.get_practice_overview(subject_id, chapter_id, question_id)

        if method == "POST" and path == "/practice/submit":
            return store.submit_answers(json_body(self).get("answers", []))

        if method == "GET" and path.startswith("/practice/analysis/"):
            return store.get_analysis(int(path.split("/")[-1]))

        if method == "GET" and path == "/progress/overview":
            return store.dashboard_overview()

        if method == "GET" and path == "/progress/stats":
            return store.progress_stats()

        if method == "GET" and path == "/wrong-questions":
            return store.wrong_question_items()

        if method == "GET" and path == "/favorites":
            return store.favorite_items()

        if method == "GET" and path == "/exam-config":
            return store.exam_config()

        if method == "GET" and path == "/admin/overview":
            return store.admin_overview()

        if method == "GET" and path == "/admin/subjects":
            return {"items": store.subjects}

        if method == "GET" and path == "/admin/chapters":
            return {"items": store.chapters}

        if method == "GET" and path == "/admin/questions":
            return {"items": store.questions}

        if method == "GET" and path == "/admin/papers":
            return {"items": [{"id": 1, "name": "2025 江苏专转本计算机类真题"}]}

        if method == "GET" and path == "/admin/users":
            return {"items": [store.user_profile(user) for user in store.users]}

        if method == "GET" and path == "/admin/exam-config":
            return store.exam_config()

        if method == "GET" and path == "/admin/ai/review":
            return {"items": [{"id": 1, "title": "AI 生成数据库题", "status": "pending_review"}]}

        if method == "POST" and path == "/ai/generate":
            return store.ai_generate(json_body(self))

        if method == "GET" and path == "/ai/recommend":
            return {
                "title": "数据库 where / having 强化题",
                "description": "基于最近错题与薄弱知识点生成的 10 题强化练习。",
            }

        if method == "GET" and path == "/syllabus":
            return {
                "items": [
                    {"subject": "高等数学", "chapter": "导数与微分", "knowledgePointCount": 18},
                    {"subject": "计算机类专业课", "chapter": "数据库基础", "knowledgePointCount": 24},
                ]
            }

        raise AppError(404, f"未找到路径: {path}")

    def send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), DevHandler)
    print("Denkoge dev API listening on http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    run()
