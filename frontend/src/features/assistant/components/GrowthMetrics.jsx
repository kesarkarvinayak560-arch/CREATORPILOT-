import { MetricTile } from "@/shared/components/MetricTile";
import { compact } from "@/shared/utils/format";

/** Cadence now vs. target, plus the creator's baselines. */
export function GrowthMetrics({ plan, baselines = [] }) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {plan && (
        <>
          <MetricTile label="Uploads / week now" value={Number(plan.uploads_per_week_now ?? 0).toFixed(1)} />
          <MetricTile label="Target" value={plan.uploads_per_week_target ?? "-"} />
        </>
      )}
      {baselines.slice(0, 2).map((b) => (
        <MetricTile key={b.metric} label={`Median ${b.metric.replace(/_/g, " ")}`} value={compact(b.median)} hint={`${b.sample_size} videos`} />
      ))}
    </div>
  );
}
