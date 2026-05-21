from typing import Literal

from pydantic import BaseModel, EmailStr, Field, model_validator


UserRole = Literal["student", "admin"]
QuestionType = Literal[
    "single_choice",
    "multiple_choice",
    "true_false",
    "programming",
    "math",
]
QuestionSource = Literal["manual", "past_exam", "ai_generated"]
QuestionDifficulty = Literal["easy", "medium", "hard"]


class UserProfile(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole


class AuthPayload(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class RegisterPayload(BaseModel):
    name: str = Field(min_length=2, max_length=20)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthTransportPayload(BaseModel):
    email: str | None = None
    password: str | None = None
    encryptedEmail: str | None = None
    encryptedPassword: str | None = None
    keyId: str | None = None

    @model_validator(mode="after")
    def validate_transport(self) -> "AuthTransportPayload":
        if not (self.email or self.encryptedEmail):
            raise ValueError("缺少邮箱")
        if not (self.password or self.encryptedPassword):
            raise ValueError("缺少密码")
        if (self.encryptedEmail or self.encryptedPassword) and not self.keyId:
            raise ValueError("缺少加密密钥标识")
        return self


class RegisterTransportPayload(BaseModel):
    name: str = Field(min_length=2, max_length=20)
    email: str | None = None
    password: str | None = None
    encryptedEmail: str | None = None
    encryptedPassword: str | None = None
    keyId: str | None = None

    @model_validator(mode="after")
    def validate_transport(self) -> "RegisterTransportPayload":
        if not (self.email or self.encryptedEmail):
            raise ValueError("缺少邮箱")
        if not (self.password or self.encryptedPassword):
            raise ValueError("缺少密码")
        if (self.encryptedEmail or self.encryptedPassword) and not self.keyId:
            raise ValueError("缺少加密密钥标识")
        return self


class AuthPublicKeyResponse(BaseModel):
    keyId: str
    algorithm: Literal["RSA-OAEP-256"] = "RSA-OAEP-256"
    publicKeyPem: str


class AuthResponse(BaseModel):
    token: str
    user: UserProfile
    sessionStatus: Literal["active"] = "active"


class SubjectOut(BaseModel):
    id: int
    name: str
    slug: str
    intro: str
    teacherTip: str
    progress: int
    questionCount: int


class ChapterOut(BaseModel):
    id: int
    subjectId: int
    title: str
    summary: str
    progress: int
    estimatedMinutes: int


class SubjectDetailOut(BaseModel):
    subject: SubjectOut
    chapters: list[ChapterOut]


class SubjectProgressItem(BaseModel):
    subjectId: int
    subjectName: str
    progress: int


class QuickLink(BaseModel):
    label: str
    slug: str


class SubjectProgressDetail(BaseModel):
    subjectName: str
    progress: int
    completedChapters: int
    totalChapters: int


class DashboardOverview(BaseModel):
    countdownLabel: str
    countdownDays: int
    todayTasks: list[str]
    totalPracticeCount: int
    accuracy: float
    recentStudyMinutes: int
    aiRecommendationTitle: str
    aiRecommendationDescription: str
    subjectProgress: list[SubjectProgressItem]
    quickLinks: list[QuickLink]


class QuestionOption(BaseModel):
    id: str
    label: str
    content: str


class QuestionOut(BaseModel):
    id: int
    subjectId: int
    chapterId: int
    title: str
    stem: str
    type: QuestionType
    source: QuestionSource
    difficulty: QuestionDifficulty
    options: list[QuestionOption]
    answer: list[str]
    explanation: str
    knowledgePoints: list[str]
    codeSnippet: str | None = None
    formula: str | None = None
    mathSteps: list[str] | None = None


class QuestionPracticeOut(BaseModel):
    """刷题列表：不含标准答案。"""

    id: int
    subjectId: int
    chapterId: int
    title: str
    stem: str
    type: QuestionType
    source: QuestionSource
    difficulty: QuestionDifficulty
    options: list[QuestionOption]
    explanation: str
    knowledgePoints: list[str]
    codeSnippet: str | None = None
    formula: str | None = None
    mathSteps: list[str] | None = None


class PracticeOverview(BaseModel):
    subjectName: str
    chapterName: str
    questions: list[QuestionOut]


class PracticeOverviewPractice(BaseModel):
    subjectName: str
    chapterName: str
    questions: list[QuestionPracticeOut]


class AnswerSubmission(BaseModel):
    questionId: int
    answer: list[str]


class PracticeSubmitPayload(BaseModel):
    answers: list[AnswerSubmission]


class PracticeAnalysis(BaseModel):
    questionId: int
    correctAnswer: list[str]
    userAnswer: list[str]
    isCorrect: bool
    reviewStatus: Literal["auto_graded", "manual_review_required"] = "auto_graded"
    explanation: str
    knowledgePoints: list[str]
    mathSteps: list[str] | None = None
    codeExplanation: str | None = None


class PracticeSubmitResponse(BaseModel):
    analyses: list[PracticeAnalysis]


class ProgressOverview(BaseModel):
    totalAnswered: int
    totalCorrect: int
    totalWrong: int
    accuracy: float
    recentStudyTime: str
    subjectProgress: list[SubjectProgressDetail]


class WrongQuestionOut(BaseModel):
    questionId: int
    title: str
    subjectName: str
    wrongCount: int
    latestWrongAt: str


class FavoriteQuestionOut(BaseModel):
    questionId: int
    title: str
    subjectName: str
    savedAt: str


class ExamConfigOut(BaseModel):
    examName: str
    examDate: str
    countdownEnabled: bool
    countdownCopy: str


class AdminOverview(BaseModel):
    totalUsers: int
    activeUsersToday: int
    totalQuestions: int
    totalPastPapers: int
    pendingAiReviews: int
    averageAccuracy: float


class AiGeneratePayload(BaseModel):
    subject: str
    chapter: str
    type: QuestionType
    difficulty: QuestionDifficulty
    count: int = Field(ge=1, le=10)


class AiRecommendationOut(BaseModel):
    title: str
    description: str


class AiQuestionDraft(BaseModel):
    title: str
    stem: str
    type: QuestionType
    difficulty: QuestionDifficulty
    options: list[QuestionOption]
    answer: list[str]
    explanation: str
    knowledgePoints: list[str]
