export type UserRole = "student" | "admin";

export type QuestionType =
  | "single_choice"
  | "multiple_choice"
  | "true_false"
  | "programming"
  | "math";

export type QuestionSource = "manual" | "past_exam" | "ai_generated";
export type QuestionDifficulty = "easy" | "medium" | "hard";

export interface UserProfile {
  id: number;
  name: string;
  email: string;
  role: UserRole;
}

export interface AuthResponse {
  token: string;
  user: UserProfile;
  sessionStatus: "active";
}

export interface AuthPublicKeyResponse {
  keyId: string;
  algorithm: "RSA-OAEP-256";
  publicKeyPem: string;
}

export interface Subject {
  id: number;
  name: string;
  slug: string;
  intro: string;
  teacherTip: string;
  progress: number;
  questionCount: number;
}

export interface Chapter {
  id: number;
  subjectId: number;
  title: string;
  summary: string;
  progress: number;
  estimatedMinutes: number;
}

export interface DashboardOverview {
  countdownLabel: string;
  countdownDays: number;
  todayTasks: string[];
  totalPracticeCount: number;
  accuracy: number;
  recentStudyMinutes: number;
  aiRecommendationTitle: string;
  aiRecommendationDescription: string;
  subjectProgress: Array<{
    subjectId: number;
    subjectName: string;
    progress: number;
  }>;
  quickLinks: Array<{
    label: string;
    slug: string;
  }>;
}

export interface QuestionOption {
  id: string;
  label: string;
  content: string;
}

export interface Question {
  id: number;
  subjectId: number;
  chapterId: number;
  title: string;
  stem: string;
  type: QuestionType;
  source: QuestionSource;
  difficulty: QuestionDifficulty;
  options: QuestionOption[];
  answer: string[];
  explanation: string;
  knowledgePoints: string[];
  codeSnippet?: string;
  formula?: string;
  mathSteps?: string[];
}

/** 刷题列表接口不返回标准答案时，answer 可能缺失 */
export type PracticeQuestion = Omit<Question, "answer"> & { answer?: string[] };

export interface PracticeAnalysis {
  questionId: number;
  correctAnswer: string[];
  userAnswer: string[];
  isCorrect: boolean;
  reviewStatus: "auto_graded" | "manual_review_required";
  explanation: string;
  knowledgePoints: string[];
  mathSteps?: string[];
  codeExplanation?: string;
}

export interface PracticeOverview {
  subjectName: string;
  chapterName: string;
  questions: PracticeQuestion[];
}

export interface ProgressOverview {
  totalAnswered: number;
  totalCorrect: number;
  totalWrong: number;
  accuracy: number;
  recentStudyTime: string;
  subjectProgress: Array<{
    subjectName: string;
    progress: number;
    completedChapters: number;
    totalChapters: number;
  }>;
}

export interface WrongQuestionItem {
  questionId: number;
  title: string;
  subjectName: string;
  wrongCount: number;
  latestWrongAt: string;
}

export interface FavoriteQuestionItem {
  questionId: number;
  title: string;
  subjectName: string;
  savedAt: string;
}

export interface ExamConfig {
  examName: string;
  examDate: string;
  countdownEnabled: boolean;
  countdownCopy: string;
}

export interface AdminOverview {
  totalUsers: number;
  activeUsersToday: number;
  totalQuestions: number;
  totalPastPapers: number;
  pendingAiReviews: number;
  averageAccuracy: number;
}

export interface AiGeneratePayload {
  subject: string;
  chapter: string;
  type: QuestionType;
  difficulty: QuestionDifficulty;
  count: number;
}

export interface AiRecommendation {
  title: string;
  description: string;
}

export interface AiQuestionDraft {
  title: string;
  stem: string;
  type: QuestionType;
  difficulty: QuestionDifficulty;
  options: QuestionOption[];
  answer: string[];
  explanation: string;
  knowledgePoints: string[];
}
