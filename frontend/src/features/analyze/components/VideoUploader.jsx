"use client";

import { useState } from "react";
import { buttonClass } from "@/components/ui";

const MAX_MB = 500;

/** Video file or pasted script, plus title and niche. Calls `onSubmit(FormData)`. */
export function VideoUploader({ onSubmit, busy = false, allowScript = true }) {
  const [mode, setMode] = useState("video");
  const [error, setError] = useState(null);

  function submit(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const file = form.get("file");
    if (mode === "video") {
      if (!(file instanceof File) || file.size === 0) return setError("Choose a video file first.");
      if (file.size > MAX_MB * 1024 * 1024) return setError(`Videos up to ${MAX_MB} MB for now.`);
      form.delete("script");
    } else {
      if (!String(form.get("script") ?? "").trim()) return setError("Paste your script first.");
      form.delete("file");
    }
    setError(null);
    onSubmit(form);
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-4">
      {allowScript && (
        <div role="tablist" className="flex gap-2">
          {["video", "script"].map((m) => (
            <button
              key={m}
              type="button"
              role="tab"
              aria-selected={mode === m}
              onClick={() => setMode(m)}
              className={buttonClass(mode === m ? "primary" : "ghost")}
            >
              {m === "video" ? "Video file" : "Script"}
            </button>
          ))}
        </div>
      )}
      {mode === "video" ? (
        <label className="flex flex-col gap-1.5 text-sm font-semibold">
          Video (MP4, MOV, up to {MAX_MB} MB)
          <input name="file" type="file" accept="video/*" className="rounded-xl border border-line bg-surface p-3" />
        </label>
      ) : (
        <label className="flex flex-col gap-1.5 text-sm font-semibold">
          Script or transcript
          <textarea name="script" rows={8} className="rounded-xl border border-line bg-surface p-3 font-normal" />
        </label>
      )}
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="flex flex-col gap-1.5 text-sm font-semibold">
          Working title
          <input name="title" maxLength={300} className="rounded-xl border border-line bg-surface p-3 font-normal" />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-semibold">
          Niche (optional)
          <input name="niche" maxLength={160} className="rounded-xl border border-line bg-surface p-3 font-normal" />
        </label>
      </div>
      {error && (
        <p role="alert" className="text-sm font-semibold text-bad">
          {error}
        </p>
      )}
      <div>
        <button type="submit" disabled={busy} className={buttonClass("primary", "lg")}>
          {busy ? "Starting..." : "Analyse"}
        </button>
      </div>
    </form>
  );
}
