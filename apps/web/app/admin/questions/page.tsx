"use client";

import { useEffect, useState } from "react";
import { Table, Tag } from "antd";
import type { Question } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

export default function AdminQuestionsPage() {
  const [items, setItems] = useState<Question[]>([]);

  useEffect(() => {
    apiRequest<{ items: Question[] }>("/admin/questions").then((data) => setItems(data.items));
  }, []);

  return (
    <AppShell title="题库管理" subtitle="查看题型、难度、来源和知识点分布" admin>
      <Table
        className="panel-card"
        rowKey="id"
        dataSource={items}
        pagination={{ pageSize: 6 }}
        columns={[
          { title: "题目", dataIndex: "title" },
          { title: "题型", dataIndex: "type", render: (value: string) => <Tag>{value}</Tag> },
          { title: "难度", dataIndex: "difficulty" },
          { title: "来源", dataIndex: "source" },
          {
            title: "知识点",
            dataIndex: "knowledgePoints",
            render: (value: string[]) => value.join(" / ")
          }
        ]}
      />
    </AppShell>
  );
}

