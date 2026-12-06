import { Pill } from "@/components/ui";
import { clampScore, scoreTone } from "@/shared/utils/format";

function Bar({ label, signal, invert = false }) {
  if (!signal) return null;
  const value = clampScore((signal.value ?? 0) * (signal.value <= 1 ? 100 : 1));
  return (
    <div>
      <div className="flex justify-between text-[13px] text-muted">
        <span>{label}</span>
        <span>{signal.label}</span>
      </div>
      <div className="mt-1 h-1.5 rounded-full bg-chip">
        <div className={`h-1.5 rounded-full ${invert ? "bg-warn" : "bg-good"}`} style={{ width: `${value}%` }} />
      </div>
    </div>
  );
}

/** Demand vs. competition, with the combined opportunity score. */
export function OpportunityScore({ score, signals }) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-2">
        <span className="text-[13px] font-semibold text-muted">Opportunity</span>
        <Pill tone={scoreTone(score)}>{clampScore(score)}</Pill>
      </div>
      <Bar label="Demand" signal={signals?.demand} />
      <Bar label="Competition" signal={signals?.competition} invert />
      <Bar label="Earning" signal={signals?.earning} />
    </div>
  );
}
