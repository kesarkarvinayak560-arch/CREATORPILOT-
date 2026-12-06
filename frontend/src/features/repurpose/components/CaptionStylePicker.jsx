import { CAPTION_STYLES } from "@/shared/constants";

/**
 * Caption style choice. The renderer currently burns in one server-wide style
 * (CLIP_CAPTION_COLOR / CLIP_CAPTION_FONT_SIZE), so pass `disabled` to show it read-only.
 */
export function CaptionStylePicker({ value = "bold", onChange, disabled = false }) {
  return (
    <fieldset className="flex flex-wrap gap-2" disabled={disabled}>
      <legend className="mb-2 text-sm font-semibold">Caption style</legend>
      {CAPTION_STYLES.map((s) => (
        <label
          key={s.key}
          className={`rounded-xl border px-3 py-2 text-sm ${value === s.key ? "border-marigold bg-marigold-soft" : "border-line"} ${disabled ? "opacity-60" : "cursor-pointer"}`}
        >
          <input type="radio" name="caption_style" value={s.key} checked={value === s.key} onChange={() => onChange?.(s.key)} className="sr-only" />
          <span className="font-semibold">{s.label}</span>
          <span className="block text-[12px] text-muted">{s.hint}</span>
        </label>
      ))}
    </fieldset>
  );
}
