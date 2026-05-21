"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Button, Card, List, Skeleton, Tag, Typography } from "antd";
import type { FavoriteQuestionItem } from "@denkoge/contracts";
import { AppShell } from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { cache } from "@/lib/cache";

export default function FavoritesPage() {
  const [items, setItems] = useState<FavoriteQuestionItem[]>(() =>
    cache.get<FavoriteQuestionItem[]>("api:/favorites") ?? []
  );

  useEffect(() => {
    apiRequest<FavoriteQuestionItem[]>("/favorites", { useCache: true }).then(setItems);
  }, []);

  return (
    <AppShell title="收藏题" subtitle="集中复习重点题目，随时回到对应练习位置">
      {!items.length ? (
        <Skeleton active paragraph={{ rows: 8 }} />
      ) : (
        <Card className="panel-card">
          <List
            dataSource={items}
            renderItem={(item) => (
              <List.Item
                actions={[
                  <Link href={`/practice?question=${item.questionId}`} key="go">
                    <Button type="link">进入练习</Button>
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
                  description={`收藏时间：${item.savedAt}`}
                />
              </List.Item>
            )}
          />
        </Card>
      )}
    </AppShell>
  );
}

