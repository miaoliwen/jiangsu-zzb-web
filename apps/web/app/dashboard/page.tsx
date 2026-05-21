"use client";

import { useEffect, useState, useMemo } from "react";
import Link from "next/link";
import dynamic from "next/dynamic";
import { Card, Col, List, Progress, Row, Skeleton, Statistic, Tag, Typography } from "antd";
import type { DashboardOverview } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { cache } from "@/lib/cache";

const DashboardChart = dynamic(() => import("@/components/dashboard-chart").then(mod => ({ default: mod.DashboardChart })), {
  loading: () => <Skeleton.Node active style={{ width: '100%', height: 300 }} />,
  ssr: false
});

export default function DashboardPage() {
  const [overview, setOverview] = useState<DashboardOverview | null>(() =>
    cache.get<DashboardOverview>("api:/progress/overview")
  );

  useEffect(() => {
    apiRequest<DashboardOverview>("/progress/overview", { useCache: true }).then(setOverview);
  }, []);

  const quickLinksGrid = useMemo(() => {
    if (!overview) return null;
    return overview.quickLinks.map((link) => (
      <Col xs={12} md={8} key={link.slug}>
        <Link href={`/subjects/${link.slug}`}>
          <Card hoverable>
            <Typography.Title level={5}>{link.label}</Typography.Title>
            <Typography.Text type="secondary">进入科目学习</Typography.Text>
          </Card>
        </Link>
      </Col>
    ));
  }, [overview]);

  return (
    <AppShell title="学习首页" subtitle="今天的节奏和复习重点一屏掌握">
      {!overview ? (
        <Skeleton active paragraph={{ rows: 10 }} />
      ) : (
        <div className="page-grid">
          <div className="metric-grid">
            <Card className="panel-card"><Statistic title="考试倒计时" value={overview.countdownDays} suffix="天" /></Card>
            <Card className="panel-card"><Statistic title="总刷题数" value={overview.totalPracticeCount} /></Card>
            <Card className="panel-card"><Statistic title="整体正确率" value={overview.accuracy} suffix="%" precision={1} /></Card>
            <Card className="panel-card"><Statistic title="最近学习时长" value={overview.recentStudyMinutes} suffix="分钟" /></Card>
          </div>

          <div className="split-grid">
            <Card className="panel-card" title="各科进度">
              <DashboardChart data={overview.subjectProgress} />
            </Card>

            <Card className="panel-card" title="今日学习任务">
              <List
                dataSource={overview.todayTasks}
                renderItem={(item) => (
                  <List.Item>
                    <Tag color="blue">今日</Tag>
                    <Typography.Text>{item}</Typography.Text>
                  </List.Item>
                )}
              />
            </Card>
          </div>

          <Row gutter={[16, 16]}>
            <Col xs={24} lg={14}>
              <Card className="panel-card" title="快速入口">
                <Row gutter={[16, 16]}>
                  {quickLinksGrid}
                </Row>
              </Card>
            </Col>
            <Col xs={24} lg={10}>
              <Card className="panel-card" title="AI 推荐题">
                <Typography.Title level={4}>{overview.aiRecommendationTitle}</Typography.Title>
                <Typography.Paragraph>{overview.aiRecommendationDescription}</Typography.Paragraph>
                <Link href="/practice">
                  <Tag color="processing">进入推荐练习</Tag>
                </Link>
              </Card>
            </Col>
          </Row>

          <Card className="panel-card" title={overview.countdownLabel}>
            {overview.subjectProgress.map((item) => (
              <div key={item.subjectId} style={{ marginBottom: 14 }}>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                  <Typography.Text>{item.subjectName}</Typography.Text>
                  <Typography.Text>{item.progress}%</Typography.Text>
                </div>
                <Progress percent={item.progress} showInfo={false} />
              </div>
            ))}
          </Card>
        </div>
      )}
    </AppShell>
  );
}

