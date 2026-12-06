import { Card, Pill, SectionTitle } from "@/components/ui";
import { TagList } from "@/shared/components/TagList";
import { formatTime, pct } from "@/shared/utils/format";

function List({ title, items, empty }) {
  return (
    <Card>
      <SectionTitle>{title}</SectionTitle>
      <ul className="mt-3 flex flex-col gap-2 text-sm">
        {items?.length ? items.map((q, i) => <li key={i}>&ldquo;{q}&rdquo;</li>) : <li className="text-muted">{empty}</li>}
      </ul>
    </Card>
  );
}

/** Questions, requests, interests, segments and disengagement from comments. */
export function AudienceSignals({ result }) {
  if (!result) return null;
  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap gap-3 text-sm">
        <Pill>{result.comment_count} comments</Pill>
        <Pill tone={result.sentiment >= 0.2 ? "good" : result.sentiment <= -0.2 ? "bad" : "neutral"}>
          sentiment {result.sentiment?.toFixed?.(2) ?? "-"}
        </Pill>
      </div>
      <div className="grid gap-5 lg:grid-cols-2">
        <List title="Questions viewers ask" items={result.questions} empty="No questions found." />
        <List title="Video requests" items={result.requests} empty="No requests found." />
      </div>
      <Card>
        <SectionTitle>Interests</SectionTitle>
        <div className="mt-3">
          <TagList items={result.interests} />
        </div>
      </Card>
      {result.segments?.length > 0 && (
        <Card>
          <SectionTitle>Audience segments</SectionTitle>
          <ul className="mt-3 flex flex-col gap-2">
            {result.segments.map((s, i) => (
              <li key={i} className="flex items-center justify-between gap-3">
                <span className="font-semibold">{s.name ?? s.label}</span>
                {s.share != null && <Pill tone="highlight">{pct(s.share)}</Pill>}
              </li>
            ))}
          </ul>
        </Card>
      )}
      {result.disengagement?.length > 0 && (
        <Card>
          <SectionTitle>Where interest drops</SectionTitle>
          <ul className="mt-3 flex flex-col gap-2 text-sm">
            {result.disengagement.map((d, i) => (
              <li key={i}>
                <span className="font-semibold">{formatTime(d.start_s ?? d.at_s ?? 0)}</span> {d.reason ?? d.note ?? ""}
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  );
}
