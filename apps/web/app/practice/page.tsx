"use client";

import { Suspense, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { App as AntdApp, Button, Card, Result, Skeleton, Space, Typography } from "antd";
import type { PracticeAnalysis, PracticeOverview } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { QuestionRenderer } from "@/components/question-renderer";
import { apiRequest } from "@/lib/api";
import { cache } from "@/lib/cache";

interface SubmitResponse {
  analyses: PracticeAnalysis[];
}

function PracticePageContent() {
  const searchParams = useSearchParams();
  const subject = searchParams.get("subject");
  const chapter = searchParams.get("chapter");
  const question = searchParams.get("question");

  const query = new URLSearchParams();
  if (subject) query.set("subject", subject);
  if (chapter) query.set("chapter", chapter);
  if (question) query.set("question", question);
  const cacheKey = `api:/questions?${query.toString()}`;

  const [overview, setOverview] = useState<PracticeOverview | null>(() => cache.get<PracticeOverview>(cacheKey));
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string[]>>({});
  const [analyses, setAnalyses] = useState<Record<number, PracticeAnalysis>>({});
  const [submitted, setSubmitted] = useState(false);
  const { message } = AntdApp.useApp();

  useEffect(() => {
    apiRequest<PracticeOverview>(`/questions?${query.toString()}`, { useCache: true }).then((data) => {
      setOverview(data);
      setIndex(0);
      setAnswers({});
      setAnalyses({});
      setSubmitted(false);
    });
  }, [subject, chapter, question]);

  const currentQuestion = overview?.questions[index];
  const currentAnswer = currentQuestion ? answers[currentQuestion.id] ?? [] : [];
  const currentAnalysis = currentQuestion ? analyses[currentQuestion.id] : null;

  const completionState = useMemo(() => {
    if (!overview) return { answered: 0, total: 0 };
    const answered = Object.keys(answers).length;
    return { answered, total: overview.questions.length };
  }, [answers, overview]);

  async function handleSubmitAll() {
    if (!overview) return;

    try {
      const response = await apiRequest<SubmitResponse>("/practice/submit", {
        method: "POST",
        body: JSON.stringify({
          answers: overview.questions.map((question) => ({
            questionId: question.id,
            answer: answers[question.id] ?? []
          }))
        })
      });

      setAnalyses(
        Object.fromEntries(response.analyses.map((analysis) => [analysis.questionId, analysis]))
      );
      setSubmitted(true);
      message.success("提交成功，已生成答案解析");
    } catch (error) {
      message.error(error instanceof Error ? error.message : "提交失败");
    }
  }

  return (
    <AppShell title="做题练习" subtitle="支持普通刷题、真题练习与 AI 生成题入口">
      {!overview || !currentQuestion ? (
        <Skeleton active paragraph={{ rows: 12 }} />
      ) : (
        <div className="page-grid">
          <Card className="panel-card">
            <Space direction="vertical" size={6}>
              <Typography.Title level={4} style={{ marginBottom: 0 }}>
                {overview.subjectName}
              </Typography.Title>
              <Typography.Text type="secondary">{overview.chapterName}</Typography.Text>
              <Typography.Text>
                当前题号：{index + 1} / {overview.questions.length}，已作答 {completionState.answered} 题
              </Typography.Text>
            </Space>
          </Card>

          <Card className="panel-card">
            <QuestionRenderer
              question={currentQuestion}
              value={currentAnswer}
              submitted={submitted}
              analysis={currentAnalysis}
              onChange={(next) =>
                setAnswers((prev) => ({
                  ...prev,
                  [currentQuestion.id]: next
                }))
              }
            />
          </Card>

          <Space wrap>
            <Button disabled={index === 0} onClick={() => setIndex((prev) => prev - 1)}>
              上一题
            </Button>
            <Button
              disabled={index >= overview.questions.length - 1}
              onClick={() => setIndex((prev) => prev + 1)}
            >
              下一题
            </Button>
            <Button type="primary" onClick={handleSubmitAll} disabled={submitted}>
              提交答案
            </Button>
          </Space>

          {submitted ? (
            <Result
              status="success"
              title="本轮练习已完成"
              subTitle="你可以继续切换题目查看答案解析，或返回科目页面继续下一章节。"
            />
          ) : null}
        </div>
      )}
    </AppShell>
  );
}

export default function PracticePage() {
  return (
    <Suspense fallback={<Skeleton active paragraph={{ rows: 12 }} />}>
      <PracticePageContent />
    </Suspense>
  );
}
