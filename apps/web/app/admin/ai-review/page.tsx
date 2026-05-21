"use client";

import { useEffect, useState } from "react";
import { Table, Tag } from "antd";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

interface ReviewItem {
  id: number;
  title: string;
  status: string;
}

export default function AdminAiReviewPage() {
  const [items, setItems] = useState<ReviewItem[]>([]);

  useEffect(() => {
    apiRequest<{ items: ReviewItem[] }>("/admin/ai/review").then((data) => setItems(data.items));
  }, []);

  return (
    <AppShell title="AI 审核" subtitle="查看当前待审核的 AI 题目样例数据" admin>
      <Table
        className="panel-card"
        rowKey="id"
        dataSource={items}
        pagination={false}
        columns={[
          { title: "ID", dataIndex: "id" },
          { title: "题目", dataIndex: "title" },
          { title: "状态", dataIndex: "status", render: (value: string) => <Tag color="orange">{value}</Tag> }
        ]}
      />
    </AppShell>
  );
}

