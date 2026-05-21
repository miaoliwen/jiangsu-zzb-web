"use client";

import { useEffect, useState } from "react";
import { Table, Tag } from "antd";
import type { UserProfile } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

export default function AdminUsersPage() {
  const [items, setItems] = useState<UserProfile[]>([]);

  useEffect(() => {
    apiRequest<{ items: UserProfile[] }>("/admin/users").then((data) => setItems(data.items));
  }, []);

  return (
    <AppShell title="用户管理" subtitle="查看用户角色和当前账户状态样例" admin>
      <Table
        className="panel-card"
        rowKey="id"
        dataSource={items}
        pagination={false}
        columns={[
          { title: "姓名", dataIndex: "name" },
          { title: "邮箱", dataIndex: "email" },
          {
            title: "角色",
            dataIndex: "role",
            render: (value: string) => <Tag color={value === "admin" ? "purple" : "blue"}>{value}</Tag>
          }
        ]}
      />
    </AppShell>
  );
}

