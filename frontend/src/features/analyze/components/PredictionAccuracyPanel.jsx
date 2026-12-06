"use client";

import { useState } from "react";
import { Card, SectionTitle, buttonClass } from "@/components/ui";
import { compact, errorMessage, pct } from "@/shared/utils/format";
import { recordOutcome } from "../services/analyzeApi";

/** Predicted vs. real once the video is live; lets the creator log numbers by hand. */
export function PredictionAccuracyPanel({ videoId, outcomes, onRecorded }) {
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);
  if (!videoId) return null;
  const obs = outcomes?.observations ?? [];
  const cmp = outcomes?.comparison;

  async function submit(e) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const num = (k) => (f.get(k) ? Number(f.get(k)) : undefined);
    setSaving(true);
    setError(null);
    try {
      await recordOutcome({
        video_id: videoId,
        views: num("views"),
        ctr: f.get("ctr") ? Number(f.get("ctr")) / 100 : undefined,
        avg_view_percentage: num("avp"),
        hours_since_publish: num("hours"),
      });
      e.currentTarget?.reset?.();
      onRecorded?.();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <Card>
      <SectionTitle>Predicted vs. real</SectionTitle>
      {cmp ? (
        <ul className="mt-3 grid gap-2 text-sm sm:grid-cols-2">
          {Object.entries(cmp).map(([k, v]) => (
            <li key={k}>
              <span className="text-muted">{k.replace(/_/g, " ")}: </span>
              <span className="font-semibold">{typeof v === "number" ? (v <= 1 ? pct(v, 1) : compact(v)) : String(v)}</span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-2 text-sm text-muted">
          {obs.length ? `${obs.length} observations logged.` : "No real numbers yet. Log them after publishing."}
        </p>
      )}
      <form onSubmit={submit} className="mt-4 grid gap-3 sm:grid-cols-5">
        <input name="views" type="number" min="0" placeholder="Views" className="rounded-xl border border-line bg-surface p-2.5" />
        <input name="ctr" type="number" min="0" max="100" step="0.1" placeholder="CTR %" className="rounded-xl border border-line bg-surface p-2.5" />
        <input name="avp" type="number" min="0" max="100" step="0.1" placeholder="Avg % viewed" className="rounded-xl border border-line bg-surface p-2.5" />
        <input name="hours" type="number" min="0" placeholder="Hours live" className="rounded-xl border border-line bg-surface p-2.5" />
        <button disabled={saving} className={buttonClass("secondary")}>
          {saving ? "Saving..." : "Log"}
        </button>
      </form>
      {error && <p role="alert" className="mt-2 text-sm text-bad">{error}</p>}
    </Card>
  );
}
