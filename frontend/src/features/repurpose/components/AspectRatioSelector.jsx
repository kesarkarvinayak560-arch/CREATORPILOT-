import { ASPECT_RATIOS } from "@/shared/constants";

/** Output format. Clips are rendered 9:16 today, so pass `disabled` to show it read-only. */
export function AspectRatioSelector({ value = "9:16", onChange, disabled = false }) {
  return (
    <fieldset className="flex flex-wrap gap-2" disabled={disabled}>
      <legend className="mb-2 text-sm font-semibold">Aspect ratio</legend>
      {ASPECT_RATIOS.map((r) => (
        <label
          key={r.key}
          className={`rounded-xl border px-3 py-2 text-sm ${value === r.key ? "border-marigold bg-marigold-soft" : "border-line"} ${disabled ? "opacity-60" : "cursor-pointer"}`}
        >
          <input type="radio" name="aspect" value={r.key} checked={value === r.key} onChange={() => onChange?.(r.key)} className="sr-only" />
          <span className="font-semibold">{r.label}</span> <span className="text-muted">{r.hint}</span>
        </label>
      ))}
    </fieldset>
  );
}
