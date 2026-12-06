import { Card, SectionTitle } from "@/components/ui";
import { humanize } from "@/shared/utils/format";

/** Weekly digest: trend direction, top videos, upcoming events, calendar. */
export function WeeklyInsights({ digest }) {
  if (!digest) return null;
  const entries = Object.entries(digest).filter(([k]) => !["kind", "sections"].includes(k));
  return (
    <Card>
      <SectionTitle>This week</SectionTitle>
      <ul className="mt-3 flex flex-col gap-2 text-sm">
        {entries.map(([k, v]) => (
          <li key={k}>
            <span className="font-semibold">{humanize(k)}: </span>
            <span className="text-muted">
              {Array.isArray(v) ? v.map((x) => (typeof x === "object" ? x.title ?? x.text ?? "" : x)).filter(Boolean).join(", ") || "-" : typeof v === "object" && v ? JSON.stringify(v) : String(v)}
            </span>
          </li>
        ))}
      </ul>
    </Card>
  );
}
