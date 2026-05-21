"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { Button, Card, List, Progress, Skeleton, Space, Tag, Typography } from "antd";
import type { Chapter, Subject } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { cache } from "@/lib/cache";

interface SubjectDetailResponse {
  subject: Subject;
  chapters: Chapter[];
}
export default function SubjectDetailPage() {
  const params = useParams<{ subjectId: string }>();
  const [data, setData] = useState<SubjectDetailResponse | null>(() =>
    cache.get<SubjectDetailResponse>(`api:/subjects/${params.subjectId}`)
  );

  useEffect(() => {
    apiRequest<SubjectDetailResponse>(`/subjects/${params.subjectId}`, { useCache: true }).then(setData);
  }, [params.subjectId]);

  return (
    <AppShell title="章节学习" subtitle="按章节进入专项练习，查看当前完成度">
      {!data ? (
        <Skeleton active paragraph={{ rows: 10 }} />
      ) : (
        <div className="page-grid">
          <Card className="panel-card">
            <Space direction="vertical" size={10}>
              <Typography.Title level={3} style={{ marginBottom: 0 }}>
                {data.subject.name}
              </Typography.Title>
              <Typography.Text type="secondary">{data.subject.intro}</Typography.Text>
              <Typography.Text>{data.subject.teacherTip}</Typography.Text>
              <Progress percent={data.subject.progress} />
            </Space>
          </Card>

          <Card className="panel-card" title="章节目录">
            <List
              dataSource={data.chapters}
              renderItem={(chapter) => (
                <List.Item
                  actions={[
                    <Link href={`/practice?subject=${data.subject.id}&chapter=${chapter.id}`} key="practice">
                      <Button type="link">进入练习</Button>
                    </Link>
                  ]}
                >
                  <List.Item.Meta
                    title={
                      <Space>
                        <Typography.Text strong>{chapter.title}</Typography.Text>
                        <Tag>{chapter.estimatedMinutes} 分钟</Tag>
                      </Space>
                    }
                    description={
                      <div>
                        <Typography.Text type="secondary">{chapter.summary}</Typography.Text>
                        <Progress percent={chapter.progress} style={{ marginTop: 12 }} />
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        </div>
      )}
    </AppShell>
  );
}

