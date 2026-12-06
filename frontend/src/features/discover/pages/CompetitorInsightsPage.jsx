"use client";

import { Card, PageHeader, Pill, SectionTitle, buttonClass } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { compact, splitLines } from "@/shared/utils/format";
import { CompetitorCard } from "../components/CompetitorCard";
import { DiscoverNav } from "../components/DiscoverNav";
import { analyzeCompetitors } from "../services/discoverApi";

/** Benchmark against public channels: patterns, posting days, gaps and breakouts. */
export function CompetitorInsightsPage() {
  const res = useAsync(analyzeCompetitors);
  const d = res.data;

  function submit(e) {
    e.preventDefault();
    const refs = splitLines(new FormData(e.currentTarget).get("refs")).slice(0, 5);
    if (refs.length) res.run({ channel_refs: refs });
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Competitor insights" subtitle="Public data only. Small channels breaking out are the strongest signal there's room to compete." />
      <DiscoverNav />
      <Card>
        <form onSubmit={submit} className="flex flex-col gap-4">
          <textarea name="refs" rows={4} required placeholder={"@handle or channel URL, one per line (up to 5)"} className="rounded-xl border border-line bg-surface p-3" />
          <div>
            <button disabled={res.loading} className={buttonClass("primary", "lg")}>
              {res.loading ? "Comparing..." : "Compare"}
            </button>
          </div>
        </form>
      </Card>
      <AsyncContent loading={res.loading} error={res.error}>
        {d && (
          <div className="flex flex-col gap-6">
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {d.creator && <CompetitorCard channel={{ ...d.creator, name: `${d.creator.name} (you)` }} />}
              {d.competitors.map((c) => (
                <CompetitorCard key={c.name} channel={c} you={d.creator} />
              ))}
            </div>
            <div className="grid gap-5 lg:grid-cols-2">
              <Card>
                <SectionTitle>Content gaps</SectionTitle>
                <ul className="mt-3 flex flex-col gap-3">
                  {d.gaps.map((g, i) => (
                    <li key={i}>
                      <div className="font-semibold">{g.topic ?? g.title}</div>
                      {g.why && <div className="text-sm text-muted">{g.why}</div>}
                    </li>
                  ))}
                  {!d.gaps.length && <li className="text-sm text-muted">No clear gaps found.</li>}
                </ul>
              </Card>
              <Card>
                <SectionTitle>Breakouts</SectionTitle>
                <ul className="mt-3 flex flex-col gap-3">
                  {d.breakouts.map((b, i) => (
                    <li key={i} className="flex items-start justify-between gap-3">
                      <div>
                        <div className="font-semibold">{b.title}</div>
                        <div className="text-sm text-muted">
                          {b.channel_title} - {compact(b.views)} views
                        </div>
                      </div>
                      {b.multiple && <Pill tone="good">{Number(b.multiple).toFixed(1)}x</Pill>}
                    </li>
                  ))}
                  {!d.breakouts.length && <li className="text-sm text-muted">No breakouts yet.</li>}
                </ul>
              </Card>
              <Card>
                <SectionTitle>Patterns that work</SectionTitle>
                <ul className="mt-3 flex flex-col gap-2 text-sm">
                  {d.patterns.map((p, i) => (
                    <li key={i}>
                      <span className="font-semibold">{p.pattern ?? p.name}</span>
                      {p.lift && <span className="text-muted"> - {Number(p.lift).toFixed(1)}x views</span>}
                    </li>
                  ))}
                  {!d.patterns.length && <li className="text-muted">Not enough videos to find patterns.</li>}
                </ul>
              </Card>
              <Card>
                <SectionTitle>When they publish</SectionTitle>
                <ul className="mt-3 flex flex-wrap gap-2">
                  {d.publishing.by_day.map((b) => (
                    <li key={b.day}>
                      <Pill tone={b.lift > 1.2 ? "good" : "neutral"}>
                        {b.day}: {b.count}
                      </Pill>
                    </li>
                  ))}
                </ul>
              </Card>
            </div>
          </div>
        )}
      </AsyncContent>
    </div>
  );
}
