"use client";

import { useState } from "react";
import { App as AntdApp, Button, Form, Input, Modal, Segmented, Space } from "antd";
import type { AuthResponse } from "@denkoge/contracts";
import { apiRequest } from "@/lib/api";
import { encryptAuthSecrets } from "@/lib/auth-encryption";
import { prefetchStudentRouteData } from "@/lib/route-prefetch";
import { saveSession } from "@/lib/session";

type AuthMode = "login" | "register";

export default function HomePage() {
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState<AuthMode>("login");
  const [loading, setLoading] = useState(false);
  const { message } = AntdApp.useApp();
  const [form] = Form.useForm();

  async function handleFinish(values: Record<string, string>) {
    setLoading(true);

    try {
      const path = mode === "login" ? "/auth/login" : "/auth/register";
      const normalizedEmail = values.email?.trim().toLowerCase() ?? "";
      const encryptedSecrets = await encryptAuthSecrets(normalizedEmail, values.password ?? "");
      const payload =
        mode === "login"
          ? encryptedSecrets
          : {
              name: values.name?.trim(),
              ...encryptedSecrets
            };
      const data = await apiRequest<AuthResponse>(path, {
        method: "POST",
        body: JSON.stringify(payload)
      });

      await saveSession(data.user, data.token);
      await prefetchStudentRouteData();
      message.success(mode === "login" ? "登录成功" : "注册成功");
      setOpen(false);
      window.location.assign(data.user.role === "admin" ? "/admin" : "/dashboard");
    } catch (error) {
      message.error(error instanceof Error ? error.message : "提交失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="home-shell">
      <section className="home-hero">
        <div className="home-content">
          <div className="home-copy">
            <h1>更清晰地学习，更稳定地推进每一步。</h1>
            <div className="home-actions">
              <Button type="primary" size="large" onClick={() => setOpen(true)}>
                登录 / 注册
              </Button>
              <Button
                size="large"
                onClick={() => {
                  setMode("register");
                  setOpen(true);
                }}
              >
                创建账号
              </Button>
            </div>
          </div>        </div>
      </section>

      <Modal
        open={open}
        onCancel={() => setOpen(false)}
        footer={null}
        className="home-auth-modal"
        width={468}
        destroyOnHidden
      >
        <Space direction="vertical" size={20} style={{ width: "100%" }}>
          <div className="home-auth-intro">
            <span className="home-auth-eyebrow">Denkoge 学习平台</span>
            <h2>{mode === "login" ? "欢迎登录" : "创建账号"}</h2>
            <p>
              {mode === "login"
                ? "使用邮箱和密码进入你的学习空间。"
                : "填写基础信息后，即可开始智能化学习。"}
            </p>
          </div>

          <Segmented<AuthMode>
            block
            value={mode}
            options={[
              { label: "登录", value: "login" },
              { label: "注册", value: "register" }
            ]}
            onChange={(value) => {
              form.resetFields();
              setMode(value);
            }}
          />

          <Form form={form} layout="vertical" onFinish={handleFinish}>
            {mode === "register" ? (
              <Form.Item
                label="姓名"
                name="name"
                normalize={(value) => (typeof value === "string" ? value.trim() : value)}
                rules={[
                  { required: true, message: "请输入姓名" },
                  { min: 2, message: "姓名至少 2 个字符" }
                ]}
              >
                <Input autoComplete="name" placeholder="请输入真实姓名" />
              </Form.Item>
            ) : null}

            <Form.Item
              label="邮箱"
              name="email"
              normalize={(value) => (typeof value === "string" ? value.trim() : value)}
              rules={[
                { required: true, message: "请输入邮箱" },
                { type: "email", message: "请输入有效邮箱地址" }
              ]}
            >
              <Input autoComplete="email" placeholder="请输入邮箱地址" />
            </Form.Item>

            <Form.Item
              label="密码"
              name="password"
              rules={[
                { required: true, message: "请输入密码" },
                ...(mode === "register" ? [{ min: 8, message: "密码至少 8 位" }] : [])
              ]}
            >
              <Input.Password
                autoComplete={mode === "register" ? "new-password" : "current-password"}
                placeholder={mode === "register" ? "至少 8 位" : "请输入密码"}
              />
            </Form.Item>

            <Button block type="primary" htmlType="submit" size="large" loading={loading}>
              {mode === "login" ? "立即登录" : "立即注册"}
            </Button>
          </Form>
        </Space>
      </Modal>
    </main>
  );
}
