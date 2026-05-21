"use client";

import { useEffect, useState } from "react";
import { Card, Descriptions, Skeleton, Tag } from "antd";
import type { ExamConfig } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

export default function AdminExamConfigPage() {
  const [config, setConfig] = useState<ExamConfig | null>(null);

  useEffect(() => {
    apiRequest<ExamConfig>("/admin/exam-config").then(setConfig);
  }, []);

  return (
    <AppShell title="考试配置" subtitle="查看考试名称、日期与倒计时文案配置" admin>
      {!config ? (
        <Skeleton active paragraph={{ rows: 6 }} />
      ) : (
        <Card className="panel-card">
          <Descriptions column={1}>
            <Descriptions.Item label="考试名称">{config.examName}</Descriptions.Item>
            <Descriptions.Item label="考试日期">{config.examDate}</Descriptions.Item>
            <Descriptions.Item label="倒计时开关">
              <Tag color={config.countdownEnabled ? "green" : "default"}>
                {config.countdownEnabled ? "已开启" : "已关闭"}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label="提醒文案">{config.countdownCopy}</Descriptions.Item>
          </Descriptions>
        </Card>
      )}
    </AppShell>
  );
}

