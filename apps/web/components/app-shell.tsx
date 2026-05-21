"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import {
  FileSearchOutlined,
  BookOutlined,
  DashboardOutlined,
  LogoutOutlined,
  SettingOutlined,
  ReadOutlined,
  RobotOutlined,
  StarOutlined,
  TrophyOutlined
} from "@ant-design/icons";
import { Alert, Avatar, Button, Layout, Menu, Space, Tag, Typography } from "antd";
import type { UserProfile } from "@denkoge/contracts";
import type { ReactNode } from "react";
import { apiRequest } from "@/lib/api";
import { clearSession, loadSession } from "@/lib/session";

const { Header, Content, Sider } = Layout;

interface AppShellProps {
  children: ReactNode;
  title: string;
  subtitle: string;
  admin?: boolean;
}

export function AppShell({
  children,
  title,
  subtitle,
  admin = false
}: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const [session, setSession] = useState<UserProfile | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    setSession(loadSession());
  }, []);

  useEffect(() => {
    function handleApiError(event: Event) {
      const detail = (event as CustomEvent<{ message?: string }>).detail;
      const message = detail?.message ?? "请求失败，请稍后重试";

      if (message === "未登录") {
        clearSession().then(() => router.push("/"));
        return;
      }

      setApiError(message);
    }

    window.addEventListener("denkoge:api-error", handleApiError);
    return () => window.removeEventListener("denkoge:api-error", handleApiError);
  }, [router]);

  const items = admin
    ? [
        { key: "/admin", icon: <DashboardOutlined />, label: <Link href="/admin">后台总览</Link> },
        { key: "/admin/subjects", icon: <ReadOutlined />, label: <Link href="/admin/subjects">科目管理</Link> },
        { key: "/admin/questions", icon: <BookOutlined />, label: <Link href="/admin/questions">题库管理</Link> },
        { key: "/admin/users", icon: <FileSearchOutlined />, label: <Link href="/admin/users">用户管理</Link> },
        { key: "/admin/ai-review", icon: <RobotOutlined />, label: <Link href="/admin/ai-review">AI 审核</Link> },
        { key: "/admin/exam-config", icon: <SettingOutlined />, label: <Link href="/admin/exam-config">考试配置</Link> }
      ]
    : [
        { key: "/dashboard", icon: <DashboardOutlined />, label: <Link href="/dashboard">学习首页</Link> },
        { key: "/subjects", icon: <ReadOutlined />, label: <Link href="/subjects">科目学习</Link> },
        { key: "/practice", icon: <BookOutlined />, label: <Link href="/practice">刷题练习</Link> },
        { key: "/progress", icon: <TrophyOutlined />, label: <Link href="/progress">学习进度</Link> },
        { key: "/wrong-book", icon: <RobotOutlined />, label: <Link href="/wrong-book">错题本</Link> },
        { key: "/favorites", icon: <StarOutlined />, label: <Link href="/favorites">收藏题</Link> }
      ];

  const selectedKey = items.find((item) => pathname.startsWith(item.key))?.key ?? pathname;

  return (
    <Layout className="app-shell">
      <Sider width={250} breakpoint="lg" collapsedWidth="0" className="app-sider">
        <Menu
          mode="inline"
          selectedKeys={[selectedKey]}
          items={items}
          className="app-menu"
        />
      </Sider>
      <Layout>
        <Header className="app-header">
          <div>
            <Typography.Title level={3} style={{ marginBottom: 4, color: "#141413" }}>
              {title}
            </Typography.Title>
            <Typography.Text type="secondary">{subtitle}</Typography.Text>
          </div>
          <Space>
            <Tag>
              {admin ? "管理员后台" : "学生端"}
            </Tag>
            <Avatar>{session?.name?.slice(0, 1) ?? "学"}</Avatar>
            <Button
              icon={<LogoutOutlined />}
              onClick={async () => {
                try {
                  await apiRequest("/auth/logout", { method: "POST" });
                } catch {
                  // Ignore API logout failures and clear local state anyway.
                }
                await clearSession();
                router.push("/");
              }}
            >
              退出
            </Button>
          </Space>
        </Header>
        <Content className="app-content">
          {apiError ? (
            <Alert
              type="error"
              showIcon
              closable
              message="数据加载失败"
              description={apiError}
              onClose={() => setApiError(null)}
              style={{ marginBottom: 16 }}
            />
          ) : null}
          {children}
        </Content>
      </Layout>
    </Layout>
  );
}
