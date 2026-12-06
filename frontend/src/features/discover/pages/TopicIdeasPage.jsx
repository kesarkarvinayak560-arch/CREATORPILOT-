"use client";

import { useState } from "react";
import { PageHeader } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { DiscoverNav } from "../components/DiscoverNav";
import { TopicCard } from "../components/TopicCard";
import { getToday } from "../services/discoverApi";

const SORTS = {
  score: (a, b) => b.score - a.score,
  demand: (a, b) => (b.signals?.demand?.value ?? 0) - (a.signals?.demand?.value ?? 0),
  competition: (a, b) => (a.signals?.competition?.value ?? 0) - (b.signals?.competition?.value ?? 0),
};

/** All scored ideas, sortable by opportunity, demand or lowest competition. */
export function TopicIdeasPage() {
  const today = useAsync(getToday, { immediate: true, args: [] });
  const [sort, setSort] = useState("score");
  const ideas = [...(today.data?.ideas ?? [])].sort(SORTS[sort]);
  return (
    <div className="flex flex-col gap-7">
      <PageHeader
        title="Topic ideas"
        subtitle="Scores are directional: demand comes from autocomplete, Trends and view counts, not real search volume."
        action={
          <label className="flex items-center gap-2 text-sm font-semibold">
            Sort by
            <select value={sort} onChange={(e) => setSort(e.target.value)} className="rounded-xl border border-line bg-surface p-2">
              <option value="score">Opportunity</option>
              <option value="demand">Demand</option>
              <option value="competition">Lowest competition</option>
            </select>
          </label>
        }
      />
      <DiscoverNav />
      <AsyncContent loading={today.loading} error={today.error} onRetry={() => today.run()}>
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {ideas.map((idea) => (
            <TopicCard key={idea.id} idea={idea} />
          ))}
        </div>
      </AsyncContent>
    </div>
  );
}
