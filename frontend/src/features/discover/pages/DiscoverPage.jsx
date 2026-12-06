"use client";

import { PageHeader, SectionTitle } from "@/components/ui";
import { formatMoney } from "@/lib/format";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { MetricTile } from "@/shared/components/MetricTile";
import { DiscoverNav } from "../components/DiscoverNav";
import { NewsFeedCard } from "../components/NewsFeedCard";
import { TopicCard } from "../components/TopicCard";
import { TrendTimeline } from "../components/TrendTimeline";
import { useDiscover } from "../hooks/useDiscover";

/** What is happening in the niche, what is worth making, and what it could earn. */
export function DiscoverPage() {
  const { today, calendar, rpm } = useDiscover();
  const r = rpm.data;
  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Discover" subtitle="Demand vs. competition for your niche, with the reasoning shown for every idea." />
      <DiscoverNav />
      {r && (
        <div className="grid gap-4 sm:grid-cols-3">
          <MetricTile label="RPM range (estimate)" value={`${formatMoney(r.low, r.currency)}-${formatMoney(r.high, r.currency)}`} hint={`basis: ${r.basis}`} />
          <MetricTile label="Ideas today" value={today.data?.ideas?.length ?? "-"} />
          <MetricTile label="News items" value={today.data?.news?.length ?? "-"} />
        </div>
      )}
      <AsyncContent loading={today.loading} error={today.error} onRetry={() => today.run()}>
        <div className="grid gap-6 xl:grid-cols-[2fr_1fr]">
          <section className="flex flex-col gap-4">
            <SectionTitle>Ideas to make</SectionTitle>
            <div className="grid gap-4 lg:grid-cols-2">
              {(today.data?.ideas ?? []).slice(0, 6).map((idea) => (
                <TopicCard key={idea.id} idea={idea} />
              ))}
            </div>
          </section>
          <section className="flex flex-col gap-4">
            <TrendTimeline title="Suggested calendar" items={calendar.data?.items ?? []} />
            <SectionTitle>Idea feed</SectionTitle>
            {(today.data?.news ?? []).slice(0, 5).map((n) => (
              <NewsFeedCard key={n.id} item={n} />
            ))}
          </section>
        </div>
      </AsyncContent>
    </div>
  );
}
