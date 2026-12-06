"use client";

import { Card, PageHeader, Pill, SectionTitle } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { AssistantNav } from "../components/AssistantNav";
import { GrowthMetrics } from "../components/GrowthMetrics";
import { getGrowthPlan } from "../services/assistantApi";

/** Four-week plan: cadence, focus areas, topics and one experiment per week. */
export function GrowthPlanPage() {
  const plan = useAsync(getGrowthPlan, { immediate: true, args: [] });
  const p = plan.data;
  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Growth plan" subtitle="A realistic cadence and one thing to test each week." />
      <AssistantNav />
      <AsyncContent loading={plan.loading} error={plan.error} onRetry={() => plan.run()}>
        {p && (
          <div className="flex flex-col gap-5">
            <GrowthMetrics plan={p} />
            <Card>
              <SectionTitle>Focus</SectionTitle>
              <ul className="mt-3 list-disc pl-5">
                {p.focus.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            </Card>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
              {p.weeks.map((w) => (
                <Card key={w.week}>
                  <h2 className="font-display text-lg font-extrabold">Week {w.week}</h2>
                  <div className="mt-2 flex gap-2">
                    <Pill>{w.long_videos} long</Pill>
                    <Pill tone="highlight">{w.shorts} Shorts</Pill>
                  </div>
                  {w.topics?.length > 0 && (
                    <ul className="mt-3 list-disc pl-5 text-sm">
                      {w.topics.map((t) => (
                        <li key={t}>{t}</li>
                      ))}
                    </ul>
                  )}
                  {w.experiment && <p className="mt-3 text-sm text-muted">Test: {w.experiment}</p>}
                </Card>
              ))}
            </div>
            {p.review && <p className="text-muted">{p.review}</p>}
          </div>
        )}
      </AsyncContent>
    </div>
  );
}
