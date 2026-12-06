import Link from "next/link";
import { Card, Pill, SectionTitle } from "@/components/ui";

/** Today's headline ideas and news, in one card. */
export function DailyBriefing({ brief }) {
  if (!brief) return null;
  return (
    <Card className="flex flex-col gap-4">
      <SectionTitle>Today in {brief.niche ?? "your niche"}</SectionTitle>
      <ul className="flex flex-col gap-3">
        {(brief.ideas ?? []).slice(0, 3).map((idea) => (
          <li key={idea.id} className="flex items-start justify-between gap-3">
            <div>
              <Link href={`/ideas/${encodeURIComponent(idea.id)}`} className="font-semibold hover:underline">
                {idea.title}
              </Link>
              <div className="text-sm text-muted">{idea.why}</div>
            </div>
            <Pill tone="highlight">{idea.score}</Pill>
          </li>
        ))}
      </ul>
      {(brief.news ?? []).length > 0 && (
        <ul className="flex flex-col gap-1 border-t border-line pt-3 text-sm">
          {brief.news.slice(0, 3).map((n) => (
            <li key={n.id}>
              <a href={n.url} target="_blank" rel="noopener noreferrer" className="hover:underline">
                {n.title}
              </a>{" "}
              <span className="text-muted">- {n.source}</span>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
