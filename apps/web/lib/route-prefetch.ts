import type { DashboardOverview, FavoriteQuestionItem, ProgressOverview, Subject } from "@denkoge/contracts";

import { apiRequest } from "@/lib/api";

export async function prefetchStudentRouteData() {
  await Promise.allSettled([
    apiRequest<DashboardOverview>("/progress/overview", { useCache: true }),
    apiRequest<Subject[]>("/subjects", { useCache: true }),
    apiRequest<ProgressOverview>("/progress/stats", { useCache: true }),
    apiRequest<FavoriteQuestionItem[]>("/favorites", { useCache: true })
  ]);
}