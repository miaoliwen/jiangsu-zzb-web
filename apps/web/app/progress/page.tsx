"use client";

import { useEffect, useState } from "react";
import { Card, Progress, Skeleton, Space, Statistic, Typography } from "antd";
import type { ProgressOverview } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { cache } from "@/lib/cache";

export default function ProgressPage() {
  const [data, setData] = useState<ProgressOverview | null>(() =>
    cache.get<ProgressOverview>("api:/progress/stats")
  );

  useEffect(() => {
    apiRequest<ProgressOverview>("/progress/stats", { useCache: true }).then(setData);
  }, []);

  return (
    <AppShell title="学习进度" subtitle="从科目、章节和答题正确率三个维度查看学习节奏">
      {!data ? (
        <Skeleton active paragraph={{ rows: 10 }} />
      ) : (
        <div className="page-grid">
          <div className="metric-grid">
            <Card className="panel-card"><Statistic title="已做题数量" value={data.totalAnswered} /></Card>
            <Card className="panel-card"><Statistic title="正确题数量" value={data.totalCorrect} /></Card>
            <Card className="panel-card"><Statistic title="错误题数量" value={data.totalWrong} /></Card>
            <Card className="panel-card"><Statistic title="正确率" value={data.accuracy} suffix="%" /></Card>
          </div>

          <Card className="panel-card" title="各科目进度">
            <Space direction="vertical" size={18} style={{ width: "100%" }}>
              {data.subjectProgress.map((item) => (
                <div key={item.subjectName}>
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                    <Typography.Text strong>{item.subjectName}</Typography.Text>
                    <Typography.Text type="secondary">
                      {item.completedChapters}/{item.totalChapters} 章节
                    </Typography.Text>
                  </div>
                  <Progress percent={item.progress} />
                </div>
              ))}
            </Space>
          </Card>
        </div>
      )}
    </AppShell>
  );
}

