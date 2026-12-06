"use client";

import { useState } from "react";
import { ErrorState } from "@/components/states";
import { Card, Pill, SectionTitle, buttonClass } from "@/components/ui";
import { errorMessage } from "@/shared/utils/format";
import { checkThumbnail } from "../services/packagingApi";

const TONE = { pass: "good", warn: "warn", fail: "bad" };

/** Mobile legibility, focus, text, faces, contrast and the timestamp corner. */
export function ThumbnailAnalyzer({ title, onResult }) {
  const [result, setResult] = useState(null);
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const image = form.get("image");
    if (!(image instanceof File) || !image.size) return setError("Choose an image first.");
    if (title) form.set("title", title);
    setBusy(true);
    setError(null);
    try {
      const r = await checkThumbnail(form);
      setResult(r);
      onResult?.(r);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card>
      <SectionTitle>Thumbnail check</SectionTitle>
      <form onSubmit={submit} className="mt-3 flex flex-wrap items-end gap-3">
        <input
          name="image"
          type="file"
          accept="image/png,image/jpeg,image/webp"
          onChange={(e) => {
            const f = e.target.files?.[0];
            setPreview(f ? URL.createObjectURL(f) : null);
          }}
          className="rounded-xl border border-line bg-surface p-2.5"
        />
        <button disabled={busy} className={buttonClass("secondary")}>
          {busy ? "Checking..." : "Check"}
        </button>
      </form>
      {error && <ErrorState message={error} />}
      {preview && (
        <div className="mt-4 flex flex-wrap items-end gap-4">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={preview} alt="Thumbnail at full size" className="w-64 rounded-lg" />
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={preview} alt="Thumbnail at phone size" className="w-28 rounded" />
        </div>
      )}
      {result && (
        <ul className="mt-4 flex flex-col gap-2">
          <li className="font-semibold">Overall {result.overall}/100</li>
          {result.checks.map((c) => (
            <li key={c.key} className="flex items-start gap-3">
              <Pill tone={TONE[c.status]}>{c.label}</Pill>
              <span className="text-sm">{c.detail}</span>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
