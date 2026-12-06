/** A labelled number, used in dashboards. */
export function MetricTile({ label, value, hint }) {
  return (
    <div className="rounded-2xl bg-surface p-5">
      <div className="text-[13px] font-semibold text-muted">{label}</div>
      <div className="mt-1 font-display text-3xl font-extrabold">{value}</div>
      {hint && <div className="mt-1 text-sm text-muted">{hint}</div>}
    </div>
  );
}
