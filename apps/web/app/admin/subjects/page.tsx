"use client";

import { useEffect, useState } from "react";
import { Table, Tag } from "antd";
import type { Subject } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

export default function AdminSubjectsPage() {
  const [items, setItems] = useState<Subject[]>([]);

  useEffect(() => {
    apiRequest<{ items: Subject[] }>("/admin/subjects").then((data) => setItems(data.items));
  }, []);

  return (
    <AppShell title="科目管理" subtitle="查看当前科目、描述和整体完成进度" admin>
      <Table
        className="panel-card"
        rowKey="id"
        dataSource={items}
        pagination={false}
        columns={[
          { title: "科目", dataIndex: "name" },
          { title: "简介", dataIndex: "intro" },
          { title: "题量", dataIndex: "questionCount" },
          {
            title: "进度",
            dataIndex: "progress",
            render: (value: number) => <Tag color="blue">{value}%</Tag>
          }
        ]}
      />
    </AppShell>
  );
}

