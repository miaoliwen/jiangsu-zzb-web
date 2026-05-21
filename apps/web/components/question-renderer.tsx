"use client";

import { Button, Checkbox, Radio, Space, Tag } from "antd";
import type { PracticeAnalysis, PracticeQuestion } from "@denkoge/contracts";
import { CodeBlock } from "@/components/code-block";
import { MathText } from "@/components/math-text";

interface QuestionRendererProps {
  question: PracticeQuestion;
  value: string[];
  submitted: boolean;
  analysis?: PracticeAnalysis | null;
  onChange: (value: string[]) => void;
}

export function QuestionRenderer({
  question,
  value,
  submitted,
  analysis,
  onChange
}: QuestionRendererProps) {
  const choiceOptions = question.options.map((option) => ({
    label: `${option.label}. ${option.content}`,
    value: option.id
  }));
  const needsManualReview = analysis?.reviewStatus === "manual_review_required";

  return (
    <div className="question-card">
      <div className="question-header">
        <div>
          <Tag color="blue">{question.type}</Tag>
          <Tag>{question.difficulty}</Tag>
          <Tag>{question.source}</Tag>
        </div>
        <div className="question-knowledge">
          {question.knowledgePoints.map((item) => (
            <Tag key={item}>{item}</Tag>
          ))}
        </div>
      </div>

      <h2>{question.title}</h2>
      <p className="question-stem">{question.stem}</p>

      {question.formula ? <MathText expression={question.formula} /> : null}
      {question.codeSnippet ? (
        <CodeBlock code={question.codeSnippet} language="javascript" />
      ) : null}

      {question.type === "single_choice" ? (
        <Radio.Group
          disabled={submitted}
          value={value[0]}
          onChange={(event) => onChange([event.target.value])}
        >
          <Space direction="vertical" size={12}>
            {choiceOptions.map((option) => (
              <Radio key={option.value} value={option.value}>
                {option.label}
              </Radio>
            ))}
          </Space>
        </Radio.Group>
      ) : null}

      {question.type === "multiple_choice" ? (
        <Checkbox.Group
          disabled={submitted}
          value={value}
          options={choiceOptions}
          onChange={(next) => onChange(next as string[])}
        />
      ) : null}

      {question.type === "true_false" ? (
        <Radio.Group
          disabled={submitted}
          value={value[0]}
          onChange={(event) => onChange([event.target.value])}
        >
          <Space direction="vertical" size={12}>
            <Radio value="true">正确</Radio>
            <Radio value="false">错误</Radio>
          </Space>
        </Radio.Group>
      ) : null}

      {question.type === "programming" ? (
        <div className="question-freeform">
          <p>程序题当前为阅读理解模式，答案提交后可查看标准解释。</p>
          <Button
            disabled={submitted}
            onClick={() => onChange(["submitted_for_review"])}
            type={value.length ? "primary" : "default"}
          >
            标记为已完成阅读
          </Button>
        </div>
      ) : null}

      {question.type === "math" ? (
        <div className="question-freeform">
          <p>高数题当前使用步骤判定模式，提交后展示标准步骤。</p>
          <Button
            disabled={submitted}
            onClick={() => onChange(["submitted_for_review"])}
            type={value.length ? "primary" : "default"}
          >
            标记为已完成作答
          </Button>
        </div>
      ) : null}

      {analysis ? (
        <div className="analysis-panel">
          <Tag color={needsManualReview ? "processing" : analysis.isCorrect ? "success" : "error"}>
            {needsManualReview ? "待复核" : analysis.isCorrect ? "回答正确" : "需要复习"}
          </Tag>
          {needsManualReview ? (
            <p>系统已记录你的作答，等待人工或 AI 复核。</p>
          ) : (
            <>
              <p>你的答案：{analysis.userAnswer.join(", ") || "未作答"}</p>
              <p>正确答案：{analysis.correctAnswer.join(", ")}</p>
            </>
          )}
          <p>{analysis.explanation}</p>
          {analysis.mathSteps?.length ? (
            <ol>
              {analysis.mathSteps.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          ) : null}
          {analysis.codeExplanation ? <p>{analysis.codeExplanation}</p> : null}
        </div>
      ) : null}
    </div>
  );
}
