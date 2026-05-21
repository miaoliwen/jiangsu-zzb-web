"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Button, Card, List, Skeleton, Tag, Typography } from "antd";
import type { WrongQuestionItem } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";

export default function WrongBookPage() {
  const [items, setItems] = useState<WrongQuestionItem[]>([]);

  useEffect(() => {
    apiRequest<WrongQuestionItem[]>("/wrong-questions").then(setItems);
  }, []);

  return (
    <AppShell title="错题本" subtitle="自动沉淀答错题目，支持回看解析与重复训练">
      {!items.length ? (
        <Skeleton active paragraph={{ rows: 8 }} />
      ) : (
        <Card className="panel-card">
          <List
            dataSource={items}
            renderItem={(item) => (
              <List.Item
                actions={[
                  <Link href={`/practice?question=${item.questionId}`} key="retry">
                    <Button type="link">重新练习</Button>
                  </Link>
                ]}
              >
                <List.Item.Meta
                  title={
                    <>
                      <Typography.Text strong>{item.title}</Typography.Text>
                      <Tag style={{ marginLeft: 8 }}>{item.subjectName}</Tag>
                    </>
                  }
                  description={`已错 ${item.wrongCount} 次，最近一次：${item.latestWrongAt}`}
                />
              </List.Item>
            )}
          />
        </Card>
      )}
    </AppShell>
  );
}

