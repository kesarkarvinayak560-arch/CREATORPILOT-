import { clampScore, scoreTone } from "@/shared/utils/format";

const COLORS = { good: "var(--color-good, #1f9d55)", warn: "var(--color-warn, #c27c0e)", bad: "var(--color-bad, #d64545)" };

/** Circular 0-100 score with a caption. */
export function ScoreRing({ score, label = "potential", size = 112 }) {
  const value = clampScore(score);
  const r = 44;
  const c = 2 * Math.PI * r;
  return (
    <div className="flex flex-col items-center gap-1" role="img" aria-label={`${value} out of 100 ${label}`}>
      <svg width={size} height={size} viewBox="0 0 100 100">
        <circle cx="50" cy="50" r={r} fill="none" stroke="currentColor" strokeOpacity="0.12" strokeWidth="9" />
        <circle
          cx="50"
          cy="50"
          r={r}
          fill="none"
          stroke={COLORS[scoreTone(value)]}
          strokeWidth="9"
          strokeLinecap="round"
          strokeDasharray={`${(value / 100) * c} ${c}`}
          transform="rotate(-90 50 50)"
        />
        <text x="50" y="56" textAnchor="middle" className="fill-current font-display" fontSize="26" fontWeight="800">
          {value}
        </text>
      </svg>
      <span className="text-[13px] font-semibold uppercase tracking-wide text-muted">{label}</span>
    </div>
  );
}
