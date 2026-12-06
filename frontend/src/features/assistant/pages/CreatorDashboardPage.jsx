"use client";

import { PageHeader } from "@/components/ui";
import { RecommendationPanel } from "@/features/analyze/components/RecommendationPanel";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { AssistantNav } from "../components/AssistantNav";
import { ChecklistPanel } from "../components/ChecklistPanel";
import { DailyBriefing } from "../components/DailyBriefing";
import { GrowthMetrics } from "../components/GrowthMetrics";
import { PostingTimeCard } from "../components/PostingTimeCard";
import { WeeklyInsights } from "../components/WeeklyInsights";
import { getChecklist, getDigest, getGrowthPlan, getOverview, getPostingTime, getRecommendations, getToday } from "../services/assistantApi";

/** Daily co-pilot view: today's ideas, open recommendations, when to post, weekly insights. */
export function CreatorDashboardPage() {
  const today = useAsync(getToday, { immediate: true, args: [] });
  const recs = useAsync(getRecommendations, { immediate: true, args: [] });
  const posting = useAsync(getPostingTime, { immediate: true, args: [] });
  const weekly = useAsync(getDigest, { immediate: true, args: ["weekly"] });
  const plan = useAsync(getGrowthPlan, { immediate: true, args: [] });
  const overview = useAsync(getOverview, { immediate: true, args: [] });
  const checklist = useAsync(getChecklist, { immediate: true, args: [{}] });

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Your dashboard" subtitle="What's happening, what to make, and what to fix first." />
      <AssistantNav />
      <GrowthMetrics plan={plan.data} baselines={overview.data?.baselines} />
      <div className="grid gap-5 xl:grid-cols-[2fr_1fr]">
        <div className="flex flex-col gap-5">
          <AsyncContent loading={today.loading} error={today.error} onRetry={() => today.run()}>
            <DailyBriefing brief={today.data} />
          </AsyncContent>
          {recs.data && <RecommendationPanel items={recs.data} title="Fix first" />}
          <WeeklyInsights digest={weekly.data} />
        </div>
        <div className="flex flex-col gap-5">
          <PostingTimeCard data={posting.data} />
          {checklist.data && <ChecklistPanel items={checklist.data} />}
        </div>
      </div>
    </div>
  );
}
