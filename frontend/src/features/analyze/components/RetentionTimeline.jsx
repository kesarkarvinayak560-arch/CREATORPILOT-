import { Card, Pill, SectionTitle } from "@/components/ui";
import { PREDICTED_NOTE } from "@/shared/constants";
import { formatTime, riskTone } from "@/shared/utils/format";

/** Drop-off map: where viewers are likely to leave, why, and the fix. */
export function RetentionTimeline({ dropoff, duration, label = "predicted" }) {
  if (!dropoff?.length) return null;
  const total = duration || dropoff[dropoff.length - 1].end_s || 1;
  return (
    <Card>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <SectionTitle>Drop-off map</SectionTitle>
        <Pill tone="highlight">{label}</Pill>
      </div>
      {label === "predicted" && <p className="mt-1 text-sm text-muted">{PREDICTED_NOTE}</p>}
      <div className="cp-timeline mt-4" aria-hidden="true">
        {dropoff.map((seg, i) => (
          <span
            key={i}
            className={`cp-risk-${seg.risk}`}
            style={{ width: `${((seg.end_s - seg.start_s) / total) * 100}%` }}
          />
        ))}
      </div>
      <ul className="mt-4 flex flex-col gap-3">
        {dropoff
          .filter((s) => s.risk !== "low" || s.fix)
          .map((seg, i) => (
            <li key={i} className="flex items-start gap-3">
              <Pill tone={riskTone(seg.risk)}>{seg.risk}</Pill>
              <div>
                <div className="font-semibold">
                  {formatTime(seg.start_s)}-{formatTime(seg.end_s)}: {seg.reason}
                </div>
                {seg.fix && <div className="text-sm text-muted">Fix: {seg.fix}</div>}
              </div>
            </li>
          ))}
      </ul>
    </Card>
  );
}
