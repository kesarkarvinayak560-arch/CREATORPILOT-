import { formatTime } from "@/shared/utils/format";

/** Where each clip sits inside the long video. */
export function ClipTimeline({ clips = [], duration, activeId, onSelect }) {
  const total = duration || Math.max(...clips.map((c) => c.end_s), 1);
  return (
    <div>
      <div className="relative h-8 rounded-lg bg-chip" role="list" aria-label="Clip positions">
        {clips.map((c) => (
          <button
            key={c.id}
            type="button"
            role="listitem"
            title={`${c.title} (${formatTime(c.start_s)}-${formatTime(c.end_s)})`}
            onClick={() => onSelect?.(c.id)}
            className={`absolute top-1 h-6 rounded ${c.id === activeId ? "bg-marigold" : "bg-marigold/50"}`}
            style={{ left: `${(c.start_s / total) * 100}%`, width: `${Math.max(((c.end_s - c.start_s) / total) * 100, 1)}%` }}
          />
        ))}
      </div>
      <div className="mt-1 flex justify-between text-[12px] text-muted">
        <span>0:00</span>
        <span>{formatTime(total)}</span>
      </div>
    </div>
  );
}
