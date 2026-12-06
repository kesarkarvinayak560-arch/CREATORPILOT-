"use client";

import { useState } from "react";
import { Card, SectionTitle, buttonClass } from "@/components/ui";

/**
 * Edit a rendered clip's packaging: title, hook text and hashtags, or delete it.
 * Timing and burned-in captions are fixed once the MP4 is rendered.
 * Remount with `key={clip.id}` to edit another clip.
 */
export function CaptionEditor({ clip, onSave, onDelete }) {
  const [draft, setDraft] = useState(clip);
  if (!clip || !draft) return null;

  const set = (k) => (e) => setDraft((d) => ({ ...d, [k]: e.target.value }));
  function save(e) {
    e.preventDefault();
    onSave(clip.id, {
      title: draft.title,
      hook: draft.hook,
      hashtags: String(Array.isArray(draft.hashtags) ? draft.hashtags.join(" ") : draft.hashtags)
        .split(/[\s,]+/)
        .filter(Boolean)
        .map((h) => (h.startsWith("#") ? h : `#${h}`)),
    });
  }

  const input = "rounded-xl border border-line bg-surface p-2.5 font-normal";
  return (
    <Card>
      <SectionTitle>Edit packaging</SectionTitle>
      <p className="mt-1 text-sm text-muted">Used when you publish. The video and its captions stay as rendered.</p>
      <form onSubmit={save} className="mt-3 flex flex-col gap-3 text-sm font-semibold">
        <label className="flex flex-col gap-1">Title<input value={draft.title} onChange={set("title")} maxLength={100} className={input} /></label>
        <label className="flex flex-col gap-1">Hook text<input value={draft.hook} onChange={set("hook")} maxLength={150} className={input} /></label>
        <label className="flex flex-col gap-1">
          Hashtags
          <input value={Array.isArray(draft.hashtags) ? draft.hashtags.join(" ") : draft.hashtags} onChange={set("hashtags")} className={input} />
        </label>
        <div className="flex gap-2">
          <button className={buttonClass("primary")}>Save</button>
          <button type="button" onClick={() => onDelete(clip.id)} className={buttonClass("danger")}>
            Remove clip
          </button>
        </div>
      </form>
    </Card>
  );
}
