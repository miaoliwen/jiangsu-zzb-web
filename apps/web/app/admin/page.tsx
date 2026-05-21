"use client";

import { useEffect, useState } from "react";
import { Card, Col, Row, Skeleton, Statistic, Table } from "antd";
import type { AdminOverview } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

const mockModules = [
  { key: "subjects", name: "科目管理", status: "已接路由" },
  { key: "chapters", name: "章节管理", status: "已接路由" },
  { key: "questions", name: "题库管理", status: "已接路由" },
  { key: "ai", name: "AI 审核", status: "已接路由" },
  { key: "exam", name: "考试配置", status: "已接路由" }
];

export default function AdminPage() {
  const [overview, setOverview] = useState<AdminOverview | null>(null);

  useEffect(() => {
    apiRequest<AdminOverview>("/admin/overview").then(setOverview);
  }, []);

  return (
    <AppShell title="管理员后台" subtitle="查看平台概况与待处理内容" admin>
      {!overview ? (
        <Skeleton active paragraph={{ rows: 8 }} />
      ) : (
        <div className="page-grid">
          <Row gutter={[16, 16]}>
            <Col xs={24} md={12} xl={8}><Card className="panel-card"><Statistic title="用户总数" value={overview.totalUsers} /></Card></Col>
            <Col xs={24} md={12} xl={8}><Card className="panel-card"><Statistic title="今日活跃用户" value={overview.activeUsersToday} /></Card></Col>
            <Col xs={24} md={12} xl={8}><Card className="panel-card"><Statistic title="题库总数" value={overview.totalQuestions} /></Card></Col>
            <Col xs={24} md={12} xl={8}><Card className="panel-card"><Statistic title="真题数量" value={overview.totalPastPapers} /></Card></Col>
            <Col xs={24} md={12} xl={8}><Card className="panel-card"><Statistic title="AI 待审核" value={overview.pendingAiReviews} /></Card></Col>
            <Col xs={24} md={12} xl={8}><Card className="panel-card"><Statistic title="系统平均正确率" value={overview.averageAccuracy} suffix="%" /></Card></Col>
          </Row>

          <Card className="panel-card" title="后台模块接入状态">
            <Table
              rowKey="key"
              pagination={false}
              dataSource={mockModules}
              columns={[
                { title: "模块", dataIndex: "name" },
                { title: "状态", dataIndex: "status" }
              ]}
            />
          </Card>
        </div>
      )}
    </AppShell>
  );
}

