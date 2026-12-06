import { Card, SectionTitle } from "@/components/ui";
import { formatTime } from "@/shared/utils/format";

/** Timestamped transcript (video) or the pasted script, with feedback moments highlighted. */
export function TranscriptPanel({ segments, script, highlights = [] }) {
  const marks = new Set(highlights.map((h) => Math.floor(h.at_s ?? -1)));
  if (!segments?.length && !script) return null;
  return (
    <Card>
      <SectionTitle>Transcript</SectionTitle>
      <div className="mt-3 max-h-80 overflow-y-auto pr-2 text-sm leading-relaxed">
        {segments?.length ? (
          <ol className="flex flex-col gap-1.5">
            {segments.map((s, i) => (
              <li key={i} className={marks.has(Math.floor(s.start)) ? "rounded-md bg-marigold-soft px-1" : ""}>
                <span className="mr-2 font-mono text-muted">{formatTime(s.start)}</span>
                {s.text}
              </li>
            ))}
          </ol>
        ) : (
          <p className="whitespace-pre-wrap">{script}</p>
        )}
      </div>
    </Card>
  );
}
