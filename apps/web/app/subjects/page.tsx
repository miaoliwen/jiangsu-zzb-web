"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Button, Card, Progress, Skeleton, Space, Typography } from "antd";
import type { Subject } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { cache } from "@/lib/cache";

export default function SubjectsPage() {
  const [subjects, setSubjects] = useState<Subject[]>(() => cache.get<Subject[]>("api:/subjects") ?? []);

  useEffect(() => {
    apiRequest<Subject[]>("/subjects", { useCache: true }).then(setSubjects);
  }, []);

  return (
    <AppShell title="科目学习" subtitle="按科目查看学习进度、章节结构与训练入口">
      {!subjects.length ? (
        <Skeleton active paragraph={{ rows: 8 }} />
      ) : (
        <div className="subject-grid">
          {subjects.map((subject) => (
            <Card className="panel-card" key={subject.id}>
              <Space direction="vertical" size={12} style={{ width: "100%" }}>
                <Typography.Title level={4} style={{ marginBottom: 0 }}>
                  {subject.name}
                </Typography.Title>
                <Typography.Text type="secondary">{subject.intro}</Typography.Text>
                <Typography.Text>{subject.teacherTip}</Typography.Text>
                <Progress percent={subject.progress} />
                <Space>
                  <Link href={`/subjects/${subject.slug}`}>
                    <Button type="primary">查看章节</Button>
                  </Link>
                  <Link href={`/practice?subject=${subject.id}`}>
                    <Button>开始练习</Button>
                  </Link>
                </Space>
              </Space>
            </Card>
          ))}
        </div>
      )}
    </AppShell>
  );
}

