import http from "node:http";
import { SignJWT, jwtVerify } from "jose";

const allowedOrigins = new Set([
  "http://127.0.0.1:3000",
  "http://localhost:3000"
]);

const JWT_SECRET = new TextEncoder().encode(
  process.env.DENKOGE_JWT_SECRET ?? "denkoge-dev-secret-change-in-production"
);

async function mintToken(user) {
  return new SignJWT({
    sub: String(user.id),
    email: user.email,
    role: user.role,
    name: user.name
  })
    .setProtectedHeader({ alg: "HS256" })
    .setIssuedAt()
    .setExpirationTime("7d")
    .sign(JWT_SECRET);
}

async function verifyAuth(request) {
  const auth = request.headers.authorization ?? "";
  let raw = null;
  if (auth.startsWith("Bearer ")) raw = auth.slice(7).trim();
  if (!raw) raw = parseCookies(request.headers.cookie ?? "").dg_token;
  if (!raw) return null;
  try {
    const { payload } = await jwtVerify(raw, JWT_SECRET, { algorithms: ["HS256"] });
    return {
      id: Number(payload.sub),
      email: String(payload.email),
      role: String(payload.role),
      name: String(payload.name)
    };
  } catch {
    return null;
  }
}

const store = {
  examName: "2027 江苏专转本考试",
  examDate: "2027-03-20",
  users: [
    { id: 1, name: "张同学", email: "student@denkoge.cn", password: "12345678", role: "student" },
    { id: 2, name: "管理员", email: "admin@denkoge.cn", password: "12345678", role: "admin" }
  ],
  subjects: [
    {
      id: 1,
      name: "高等数学",
      slug: "gaoshu",
      intro: "以函数、极限、导数、积分为主线，覆盖专转本高数核心题型。",
      teacherTip: "先把基础概念题稳定到 85% 以上，再进入综合计算题。",
      progress: 72,
      questionCount: 340
    },
    {
      id: 2,
      name: "大学生英语四级",
      slug: "yingyu",
      intro: "聚焦词汇、语法、阅读与翻译能力，适配江苏专转本英语复习。",
      teacherTip: "每天保持单词复现和长难句分析，阅读正确率提升会更快。",
      progress: 63,
      questionCount: 280
    },
    {
      id: 3,
      name: "计算机一级",
      slug: "computer-basic",
      intro: "覆盖办公自动化、基础网络、操作系统与程序基础。",
      teacherTip: "刷题时把易错概念打包记忆，能显著提升客观题稳定性。",
      progress: 81,
      questionCount: 210
    },
    {
      id: 4,
      name: "江苏专转本计算机类专业课",
      slug: "major-computer",
      intro: "包含数据结构、操作系统、数据库与程序设计基础。",
      teacherTip: "专业课建议按章节连练，做完马上复盘知识点。",
      progress: 58,
      questionCount: 420
    },
    {
      id: 5,
      name: "专业综合基础理论",
      slug: "major-theory",
      intro: "知识网络跨度大，适合通过错题归因建立系统性理解。",
      teacherTip: "先做章节题，再进真题，知识体系更稳。",
      progress: 49,
      questionCount: 180
    },
    {
      id: 6,
      name: "专业综合操作技能",
      slug: "major-skill",
      intro: "覆盖操作题、程序阅读与项目型基础能力训练。",
      teacherTip: "训练时重点记录步骤错误，不只盯最终结果。",
      progress: 44,
      questionCount: 160
    }
  ],
  chapters: [
    { id: 101, subjectId: 1, title: "极限与连续", summary: "极限运算、无穷小比较与连续性判定。", progress: 80, estimatedMinutes: 45 },
    { id: 102, subjectId: 1, title: "导数与微分", summary: "导数定义、求导法则与微分应用。", progress: 68, estimatedMinutes: 55 },
    { id: 201, subjectId: 2, title: "词汇与语法", summary: "高频词汇、句法结构与语法辨析。", progress: 70, estimatedMinutes: 40 },
    { id: 202, subjectId: 2, title: "阅读理解", summary: "主旨判断、推理题和细节定位。", progress: 58, estimatedMinutes: 50 },
    { id: 301, subjectId: 3, title: "办公自动化", summary: "Word、Excel、PowerPoint 高频操作考点。", progress: 88, estimatedMinutes: 35 },
    { id: 401, subjectId: 4, title: "数据库基础", summary: "关系模型、SQL 语法与事务基础。", progress: 61, estimatedMinutes: 60 }
  ],
  questions: [
    {
      id: 1,
      subjectId: 1,
      chapterId: 101,
      title: "极限计算",
      stem: "求 \\(\\lim_{x \\to 0} \\frac{\\sin x}{x}\\) 的值。",
      type: "single_choice",
      source: "past_exam",
      difficulty: "easy",
      options: [
        { id: "A", label: "A", content: "0" },
        { id: "B", label: "B", content: "1" },
        { id: "C", label: "C", content: "不存在" },
        { id: "D", label: "D", content: "-1" }
      ],
      answer: ["B"],
      explanation: "这是经典重要极限，结果恒等于 1。",
      knowledgePoints: ["重要极限", "三角函数"],
      formula: String.raw`\lim_{x \to 0} \frac{\sin x}{x} = 1`,
      mathSteps: ["识别为高等数学中的重要极限。", "根据标准结论可直接得到结果为 1。"]
    },
    {
      id: 2,
      subjectId: 4,
      chapterId: 401,
      title: "SQL 查询判断",
      stem: "下列关于 SELECT 查询的说法，正确的是哪些？",
      type: "multiple_choice",
      source: "manual",
      difficulty: "medium",
      options: [
        { id: "A", label: "A", content: "WHERE 用于过滤行" },
        { id: "B", label: "B", content: "ORDER BY 用于排序" },
        { id: "C", label: "C", content: "GROUP BY 用于删除重复行" },
        { id: "D", label: "D", content: "HAVING 可过滤分组结果" }
      ],
      answer: ["A", "B", "D"],
      explanation: "GROUP BY 用于分组，不直接删除重复行，去重更常见的是 DISTINCT。",
      knowledgePoints: ["SQL", "SELECT 查询"],
      codeSnippet: "SELECT name, score FROM students WHERE score > 80 ORDER BY score DESC;"
    },
    {
      id: 3,
      subjectId: 2,
      chapterId: 201,
      title: "英语判断题",
      stem: "句子 'Hardly had he arrived when it started to rain.' 使用了倒装结构。",
      type: "true_false",
      source: "manual",
      difficulty: "easy",
      options: [],
      answer: ["true"],
      explanation: "Hardly 位于句首时，主句需要部分倒装。",
      knowledgePoints: ["倒装句", "语法"]
    },
    {
      id: 4,
      subjectId: 4,
      chapterId: 401,
      title: "程序阅读题",
      stem: "阅读以下 JavaScript 代码，判断最终输出结果。",
      type: "programming",
      source: "ai_generated",
      difficulty: "medium",
      options: [],
      answer: ["reviewed"],
      explanation: "闭包会记住外层变量环境，因此内部函数仍能访问 count。",
      knowledgePoints: ["闭包", "作用域"],
      codeSnippet: "function createCounter(){ let count = 0; return () => ++count; }\\nconst next = createCounter();\\nconsole.log(next());\\nconsole.log(next());"
    },
    {
      id: 5,
      subjectId: 1,
      chapterId: 102,
      title: "导数步骤题",
      stem: "求函数 y = x^2 e^x 的导数。",
      type: "math",
      source: "manual",
      difficulty: "medium",
      options: [],
      answer: ["reviewed"],
      explanation: "使用乘积求导法则，分别对两个因子求导再相加。",
      knowledgePoints: ["乘积求导法则", "指数函数"],
      formula: "y = x^2 e^x",
      mathSteps: [
        "设 u = x^2, v = e^x。",
        "则 u' = 2x, v' = e^x。",
        "根据 (uv)' = u'v + uv'，得 y' = e^x(x^2 + 2x)。"
      ]
    }
  ],
  practiceByUser: {
    1: [
      { questionId: 1, correct: true, subjectId: 1, graded: true },
      { questionId: 2, correct: false, subjectId: 4, graded: true },
      { questionId: 3, correct: true, subjectId: 2, graded: true },
      { questionId: 5, correct: false, subjectId: 1, graded: false }
    ]
  },
  wrongByUser: {
    1: [{ questionId: 2, wrongCount: 2, latestWrongAt: "2026-05-09 21:10" }]
  },
  favoritesByUser: {
    1: [
      { questionId: 1, savedAt: "2026-05-05 19:45" },
      { questionId: 4, savedAt: "2026-05-08 08:16" }
    ]
  }
};

function json(response, status, payload, origin, extraHeaders = {}) {
  response.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    ...(origin && allowedOrigins.has(origin)
      ? {
          "Access-Control-Allow-Origin": origin,
          "Access-Control-Allow-Credentials": "true"
        }
      : {}),
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
    ...extraHeaders
  });
  response.end(JSON.stringify(payload));
}

function parseCookies(cookieHeader = "") {
  return Object.fromEntries(
    cookieHeader
      .split(";")
      .map((item) => item.trim())
      .filter(Boolean)
      .map((item) => {
        const [key, ...rest] = item.split("=");
        return [key, rest.join("=")];
      })
  );
}

function getBody(request) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    request.on("data", (chunk) => chunks.push(chunk));
    request.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf8") || "{}";
        resolve(JSON.parse(raw));
      } catch (error) {
        reject(error);
      }
    });
    request.on("error", reject);
  });
}

function userProfile(user) {
  const { password, ...rest } = user;
  return rest;
}

function getSubjectDetail(slug) {
  const subject = store.subjects.find((item) => item.slug === slug);
  if (!subject) {
    throw new Error("科目不存在");
  }
  return {
    subject,
    chapters: store.chapters.filter((item) => item.subjectId === subject.id)
  };
}

function practiceList(userId) {
  if (!store.practiceByUser[userId]) store.practiceByUser[userId] = [];
  return store.practiceByUser[userId];
}

function wrongList(userId) {
  if (!store.wrongByUser[userId]) store.wrongByUser[userId] = [];
  return store.wrongByUser[userId];
}

function favoritesList(userId) {
  if (!store.favoritesByUser[userId]) store.favoritesByUser[userId] = [];
  return store.favoritesByUser[userId];
}

function getPracticeOverview(subjectId, chapterId, questionId) {
  let questions = store.questions;
  if (questionId) questions = questions.filter((item) => item.id === questionId);
  if (subjectId) questions = questions.filter((item) => item.subjectId === subjectId);
  if (chapterId) questions = questions.filter((item) => item.chapterId === chapterId);
  if (!questions.length) {
    const error = new Error("未找到匹配题目");
    error.statusCode = 404;
    throw error;
  }

  const subject = store.subjects.find((item) => item.id === questions[0].subjectId) ?? store.subjects[0];
  const chapter = store.chapters.find((item) => item.id === questions[0].chapterId) ?? store.chapters[0];

  const stripped = questions.map(({ answer: _a, ...rest }) => rest);

  return {
    subjectName: subject.name,
    chapterName: chapter.title,
    questions: stripped
  };
}

function getAnalysis(questionId) {
  const question = store.questions.find((item) => item.id === questionId);
  if (!question) {
    throw new Error("题目不存在");
  }
  const manual = question.type === "programming" || question.type === "math";
  return {
    questionId: question.id,
    correctAnswer: question.answer,
    userAnswer: [],
    isCorrect: false,
    reviewStatus: manual ? "manual_review_required" : "auto_graded",
    explanation: question.explanation,
    knowledgePoints: question.knowledgePoints,
    mathSteps: question.mathSteps ?? null,
    codeExplanation:
      question.type === "programming" ? "程序题解释会根据标准答案和代码执行过程生成。" : null
  };
}

function submitAnswers(userId, items) {
  const records = practiceList(userId);
  const wrongs = wrongList(userId);
  const analyses = [];

  for (const payload of items) {
    const question = store.questions.find((item) => item.id === payload.questionId);
    if (!question) continue;
    const userAnswer = payload.answer ?? [];
    const requiresManual = question.type === "programming" || question.type === "math";
    const isCorrect = requiresManual
      ? false
      : [...userAnswer].sort().join("|") === [...question.answer].sort().join("|");
    const reviewStatus = requiresManual ? "manual_review_required" : "auto_graded";

    analyses.push({
      questionId: question.id,
      correctAnswer: question.answer,
      userAnswer,
      isCorrect,
      reviewStatus,
      explanation: question.explanation,
      knowledgePoints: question.knowledgePoints,
      mathSteps: question.mathSteps ?? null,
      codeExplanation:
        question.type === "programming" ? "程序题重点在于理解闭包、变量生命周期与执行顺序。" : null
    });

    const existing = records.find((r) => r.questionId === question.id);
    const wasWrong =
      existing && existing.graded !== false && existing.correct === false;
    const nextRecord = {
      questionId: question.id,
      correct: isCorrect,
      subjectId: question.subjectId,
      graded: !requiresManual
    };
    if (existing) Object.assign(existing, nextRecord);
    else records.push(nextRecord);

    if (!requiresManual && !isCorrect) {
      const wrong = wrongs.find((w) => w.questionId === question.id);
      if (wrong) {
        if (!wasWrong) wrong.wrongCount += 1;
        wrong.latestWrongAt = new Date().toISOString().slice(0, 16).replace("T", " ");
      } else {
        wrongs.push({
          questionId: question.id,
          wrongCount: 1,
          latestWrongAt: new Date().toISOString().slice(0, 16).replace("T", " ")
        });
      }
    }
  }

  return { analyses };
}

function dashboardOverview(userId) {
  const list = practiceList(userId);
  const answered = list.length;
  const graded = list.filter((item) => item.graded !== false);
  const correct = graded.filter((item) => item.correct).length;
  const accuracy = graded.length ? Math.round((correct / graded.length) * 1000) / 10 : 0;
  const examDate = new Date(store.examDate);
  const today = new Date();
  const days = Math.ceil((examDate.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
  return {
    countdownLabel: `距离 ${store.examName} 还有 ${days} 天`,
    countdownDays: days,
    todayTasks: ["完成高等数学导数专题 8 题", "复习错题本中的 SQL 查询题", "完成英语长难句精读 2 篇"],
    totalPracticeCount: answered,
    accuracy,
    recentStudyMinutes: 126,
    aiRecommendationTitle: "AI 推荐：薄弱知识点强化",
    aiRecommendationDescription: "系统发现你在数据库筛选条件和高数导数应用题上错误率偏高，建议优先完成 10 题强化练习。",
    subjectProgress: store.subjects.map((item) => ({
      subjectId: item.id,
      subjectName: item.name,
      progress: item.progress
    })),
    quickLinks: [
      { label: "高数", slug: "gaoshu" },
      { label: "英语", slug: "yingyu" },
      { label: "计算机一级", slug: "computer-basic" },
      { label: "专业课", slug: "major-computer" }
    ]
  };
}

function progressStats(userId) {
  const list = practiceList(userId);
  const graded = list.filter((item) => item.graded !== false);
  const totalAnswered = list.length;
  const totalCorrect = graded.filter((item) => item.correct).length;
  const totalWrong = graded.length - totalCorrect;
  const accuracy = graded.length ? Math.round((totalCorrect / graded.length) * 1000) / 10 : 0;
  return {
    totalAnswered,
    totalCorrect,
    totalWrong,
    accuracy,
    recentStudyTime: "2026-05-10 09:20",
    subjectProgress: store.subjects.map((subject) => ({
      subjectName: subject.name,
      progress: subject.progress,
      completedChapters: store.chapters.filter(
        (chapter) => chapter.subjectId === subject.id && chapter.progress >= 60
      ).length,
      totalChapters:
        store.chapters.filter((chapter) => chapter.subjectId === subject.id).length || 1
    }))
  };
}

function wrongQuestionItems(userId) {
  return wrongList(userId).map((item) => {
    const question = store.questions.find((questionItem) => questionItem.id === item.questionId);
    const subject = store.subjects.find((subjectItem) => subjectItem.id === question.subjectId);
    return {
      questionId: question.id,
      title: question.title,
      subjectName: subject.name,
      wrongCount: item.wrongCount,
      latestWrongAt: item.latestWrongAt
    };
  });
}

function favoriteItems(userId) {
  return favoritesList(userId).map((item) => {
    const question = store.questions.find((questionItem) => questionItem.id === item.questionId);
    const subject = store.subjects.find((subjectItem) => subjectItem.id === question.subjectId);
    return {
      questionId: question.id,
      title: question.title,
      subjectName: subject.name,
      savedAt: item.savedAt
    };
  });
}

function examConfig() {
  return {
    examName: store.examName,
    examDate: store.examDate,
    countdownEnabled: true,
    countdownCopy: "距离目标考试越来越近，今天也要稳稳推进一小步。"
  };
}

function aggregateAccuracy() {
  let tc = 0;
  let tg = 0;
  for (const uid of Object.keys(store.practiceByUser)) {
    const graded = practiceList(Number(uid)).filter((item) => item.graded !== false);
    tc += graded.filter((item) => item.correct).length;
    tg += graded.length;
  }
  return tg ? Math.round((tc / tg) * 1000) / 10 : 0;
}

function adminOverview() {
  return {
    totalUsers: store.users.length,
    activeUsersToday: 18,
    totalQuestions: store.questions.length,
    totalPastPapers: 12,
    pendingAiReviews: 6,
    averageAccuracy: aggregateAccuracy()
  };
}

function aiGenerate(payload) {
  return Array.from({ length: payload.count ?? 1 }, (_, index) => ({
    title: `${payload.subject} AI 生成题 ${index + 1}`,
    stem: `根据 ${payload.chapter} 知识点生成的示例题目。`,
    type: payload.type,
    difficulty: payload.difficulty,
    options: [
      { id: "A", label: "A", content: "示例选项 A" },
      { id: "B", label: "B", content: "示例选项 B" }
    ],
    answer: ["A"],
    explanation: "这是 AI 适配层返回的演示数据，后续可接真实模型。",
    knowledgePoints: [payload.chapter]
  }));
}

const server = http.createServer(async (request, response) => {
  const origin = request.headers.origin;

  if (request.method === "OPTIONS") {
    response.writeHead(204, {
      ...(origin && allowedOrigins.has(origin)
        ? {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true"
          }
        : {}),
      "Access-Control-Allow-Headers": "Content-Type, Authorization",
      "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
    });
    response.end();
    return;
  }

  const url = new URL(request.url ?? "/", "http://127.0.0.1:8000");
  const path = url.pathname;
  const query = url.searchParams;

  try {
    if (request.method === "GET" && path === "/health") {
      json(response, 200, { status: "ok" }, origin);
      return;
    }

    if (request.method === "POST" && path === "/auth/login") {
      const body = await getBody(request);
      const user = store.users.find(
        (item) => item.email === body.email && item.password === body.password
      );
      if (!user) {
        json(response, 401, { detail: "邮箱或密码错误" }, origin);
        return;
      }
      const token = await mintToken(user);
      const maxAge = 60 * 60 * 24 * 7;
      json(response, 200, { token, user: userProfile(user), sessionStatus: "active" }, origin, {
        "Set-Cookie": [`dg_token=${token}; HttpOnly; Path=/; SameSite=Lax; Max-Age=${maxAge}`]
      });
      return;
    }

    if (request.method === "POST" && path === "/auth/register") {
      const body = await getBody(request);
      if (!body.password || String(body.password).length < 8) {
        json(response, 422, { detail: "密码至少 8 位" }, origin);
        return;
      }
      if (store.users.some((item) => item.email === body.email)) {
        json(response, 400, { detail: "该邮箱已注册" }, origin);
        return;
      }
      const user = {
        id: store.users.length + 1,
        name: body.name,
        email: body.email,
        password: body.password,
        role: "student"
      };
      store.users.push(user);
      const token = await mintToken(user);
      const maxAge = 60 * 60 * 24 * 7;
      json(response, 200, { token, user: userProfile(user), sessionStatus: "active" }, origin, {
        "Set-Cookie": [`dg_token=${token}; HttpOnly; Path=/; SameSite=Lax; Max-Age=${maxAge}`]
      });
      return;
    }

    if (request.method === "GET" && path === "/auth/me") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      const user = store.users.find((item) => item.id === session.id);
      if (!user) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, userProfile(user), origin);
      return;
    }

    if (request.method === "POST" && path === "/auth/logout") {
      json(response, 200, { status: "ok" }, origin, {
        "Set-Cookie": ["dg_token=; Path=/; Max-Age=0; SameSite=Lax; HttpOnly"]
      });
      return;
    }

    if (request.method === "GET" && path === "/subjects") {
      json(response, 200, store.subjects, origin);
      return;
    }

    if (request.method === "GET" && path.startsWith("/subjects/")) {
      json(response, 200, getSubjectDetail(path.split("/").at(-1)), origin);
      return;
    }

    if (request.method === "GET" && path === "/questions") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      try {
        json(
          response,
          200,
          getPracticeOverview(
            query.get("subject") ? Number(query.get("subject")) : null,
            query.get("chapter") ? Number(query.get("chapter")) : null,
            query.get("question") ? Number(query.get("question")) : null
          ),
          origin
        );
      } catch (err) {
        if (err.statusCode === 404) json(response, 404, { detail: err.message }, origin);
        else throw err;
      }
      return;
    }

    if (request.method === "POST" && path === "/practice/submit") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      const body = await getBody(request);
      json(response, 200, submitAnswers(session.id, body.answers ?? []), origin);
      return;
    }

    if (request.method === "GET" && path.startsWith("/practice/analysis/")) {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, getAnalysis(Number(path.split("/").at(-1))), origin);
      return;
    }

    if (request.method === "GET" && path === "/progress/overview") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, dashboardOverview(session.id), origin);
      return;
    }

    if (request.method === "GET" && path === "/progress/stats") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, progressStats(session.id), origin);
      return;
    }

    if (request.method === "GET" && path === "/wrong-questions") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, wrongQuestionItems(session.id), origin);
      return;
    }

    if (request.method === "GET" && path === "/favorites") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, favoriteItems(session.id), origin);
      return;
    }

    if (request.method === "GET" && path === "/exam-config") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(response, 200, examConfig(), origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/overview") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, adminOverview(), origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/subjects") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, { items: store.subjects }, origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/chapters") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, { items: store.chapters }, origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/questions") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, { items: store.questions }, origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/papers") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, { items: [{ id: 1, name: "2025 江苏专转本计算机类真题" }] }, origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/users") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, { items: store.users.map((user) => userProfile(user)) }, origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/exam-config") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(response, 200, examConfig(), origin);
      return;
    }

    if (request.method === "GET" && path === "/admin/ai/review") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      if (session.role !== "admin") {
        json(response, 403, { detail: "需要管理员权限" }, origin);
        return;
      }
      json(
        response,
        200,
        { items: [{ id: 1, title: "AI 生成数据库题", status: "pending_review" }] },
        origin
      );
      return;
    }

    if (request.method === "POST" && path === "/ai/generate") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      const body = await getBody(request);
      json(response, 200, aiGenerate(body), origin);
      return;
    }

    if (request.method === "GET" && path === "/ai/recommend") {
      const session = await verifyAuth(request);
      if (!session) {
        json(response, 401, { detail: "未登录" }, origin);
        return;
      }
      json(
        response,
        200,
        {
          title: "数据库 where / having 强化题",
          description: "基于最近错题与薄弱知识点生成的 10 题强化练习。"
        },
        origin
      );
      return;
    }

    if (request.method === "GET" && path === "/syllabus") {
      json(
        response,
        200,
        {
          items: [
            { subject: "高等数学", chapter: "导数与微分", knowledgePointCount: 18 },
            { subject: "计算机类专业课", chapter: "数据库基础", knowledgePointCount: 24 }
          ]
        },
        origin
      );
      return;
    }

    json(response, 404, { detail: `未找到路径: ${path}` }, origin);
  } catch (error) {
    json(response, 500, { detail: error instanceof Error ? error.message : String(error) }, origin);
  }
});

server.listen(8000, "127.0.0.1", () => {
  console.log("Denkoge dev API listening on http://127.0.0.1:8000");
});
