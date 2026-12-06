import Link from "next/link";
import { Card } from "@/components/ui";
import { OpportunityScore } from "./OpportunityScore";

/** A scored video idea with the reasons it was suggested. */
export function TopicCard({ idea }) {
  return (
    <Card as="article" className="flex flex-col gap-4">
      <div>
        <Link href={`/ideas/${encodeURIComponent(idea.id)}`} className="font-display text-lg font-extrabold hover:underline">
          {idea.title}
        </Link>
        {idea.why && <p className="mt-1 text-sm text-muted">{idea.why}</p>}
      </div>
      {idea.reasons?.length > 0 && (
        <ul className="list-disc pl-5 text-sm">
          {idea.reasons.slice(0, 3).map((r) => (
            <li key={r}>{r}</li>
          ))}
        </ul>
      )}
      <OpportunityScore score={idea.score} signals={idea.signals} />
    </Card>
  );
}
