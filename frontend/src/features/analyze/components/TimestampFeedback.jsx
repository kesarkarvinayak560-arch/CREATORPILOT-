import { Card, Pill, SectionTitle } from "@/components/ui";
import { formatTime } from "@/shared/utils/format";

/** Top-3 fixes, then what is working and what to improve, each tied to a moment. */
export function TimestampFeedback({ strengths = [], fixes = [] }) {
  const ranked = [...fixes].sort((a, b) => (a.priority ?? 9) - (b.priority ?? 9));
  return (
    <div className="grid gap-5 lg:grid-cols-2">
      <Card>
        <SectionTitle>Fix first</SectionTitle>
        <ol className="mt-3 flex flex-col gap-3">
          {ranked.map((f, i) => (
            <li key={i} className="flex items-start gap-3">
              <Pill tone={i === 0 ? "bad" : "warn"}>{formatTime(f.at_s)}</Pill>
              <span>{f.text}</span>
            </li>
          ))}
          {!ranked.length && <li className="text-sm text-muted">No fixes found.</li>}
        </ol>
      </Card>
      <Card>
        <SectionTitle>What&apos;s working</SectionTitle>
        <ul className="mt-3 flex flex-col gap-3">
          {strengths.map((s, i) => (
            <li key={i} className="flex items-start gap-3">
              <Pill tone="good">{s.time ?? formatTime(s.at_s)}</Pill>
              <span>{s.text}</span>
            </li>
          ))}
          {!strengths.length && <li className="text-sm text-muted">Nothing stood out yet.</li>}
        </ul>
      </Card>
    </div>
  );
}
