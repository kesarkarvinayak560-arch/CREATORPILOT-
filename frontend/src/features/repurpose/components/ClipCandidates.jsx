import { Pill, buttonClass } from "@/components/ui";
import { TagList } from "@/shared/components/TagList";
import { formatTime, scoreTone } from "@/shared/utils/format";
import { clipMediaUrl } from "../services/repurposeApi";

const STATUS_TONE = { ready: "good", rendering: "highlight", queued: "neutral", failed: "bad" };

/** Rendered 9:16 clips: playable preview, score, packaging, and a download. */
export function ClipCandidates({ jobId, clips = [], selected = [], onToggle, onEdit, activeId }) {
  return (
    <ul className="flex flex-col gap-3">
      {clips.map((c) => {
        const ready = (c.rendering_status ?? "ready") === "ready";
        return (
          <li key={c.id} className={`rounded-2xl border p-4 ${c.id === activeId ? "border-marigold" : "border-line"}`}>
            <div className="flex flex-col gap-4 sm:flex-row">
              {ready && jobId ? (
                <div className="w-full max-w-xs shrink-0 overflow-hidden rounded-xl bg-black sm:w-40">
                  <video
                    className="aspect-[9/16] w-full object-contain"
                    controls
                    playsInline
                    preload="metadata"
                    src={clipMediaUrl(jobId, c.id, "preview")}
                    aria-label={`Preview: ${c.title}`}
                  />
                </div>
              ) : (
                <div className="flex aspect-[9/16] w-full max-w-xs shrink-0 items-center justify-center rounded-xl bg-chip text-sm text-muted sm:w-40">
                  {c.rendering_status}
                </div>
              )}
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-start gap-3">
                  <input
                    type="checkbox"
                    aria-label={`Select ${c.title}`}
                    checked={selected.includes(c.id)}
                    disabled={!ready}
                    onChange={() => onToggle(c.id)}
                    className="mt-1.5 size-4"
                  />
                  <div className="min-w-0 flex-1">
                    <div className="font-semibold">{c.title}</div>
                    <div className="text-sm text-muted">
                      {formatTime(c.start_s)}-{formatTime(c.end_s)} ({Math.round(c.end_s - c.start_s)}s) - {c.hook}
                    </div>
                  </div>
                  <Pill tone={scoreTone(c.score)}>{c.score}</Pill>
                  {c.rendering_status && c.rendering_status !== "ready" && (
                    <Pill tone={STATUS_TONE[c.rendering_status]}>{c.rendering_status}</Pill>
                  )}
                </div>
                <div className="mt-2">
                  <TagList items={c.hashtags} empty="" />
                </div>
                <div className="mt-3 flex flex-wrap gap-2">
                  {ready && jobId && (
                    <a href={clipMediaUrl(jobId, c.id, "download")} download className={buttonClass("secondary")}>
                      Download MP4
                    </a>
                  )}
                  {onEdit && (
                    <button type="button" onClick={() => onEdit(c.id)} className={buttonClass("ghost")}>
                      Edit packaging
                    </button>
                  )}
                </div>
              </div>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
