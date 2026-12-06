"use client";

import { useState } from "react";
import { Card, Pill, SectionTitle, buttonClass } from "@/components/ui";
import { formatTime } from "@/shared/utils/format";
import { updateRecommendation } from "../services/analyzeApi";

/** Ranked, explained recommendations the creator can mark done or dismiss. */
export function RecommendationPanel({ items = [], title = "Recommendations" }) {
  const [status, setStatus] = useState({});

  async function mark(id, next) {
    setStatus((s) => ({ ...s, [id]: next }));
    try {
      await updateRecommendation(id, next);
    } catch {
      setStatus((s) => ({ ...s, [id]: "open" }));
    }
  }

  const open = items.filter((r) => (status[r.id] ?? r.status) === "open");
  return (
    <Card>
      <SectionTitle>{title}</SectionTitle>
      <ul className="mt-3 flex flex-col gap-4">
        {open.map((r) => (
          <li key={r.id} className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                {r.at_s != null && <Pill tone="highlight">{formatTime(r.at_s)}</Pill>}
                <span className="font-semibold">{r.text}</span>
              </div>
              {r.why && <p className="mt-1 text-sm text-muted">Why: {r.why}</p>}
            </div>
            <div className="flex gap-2">
              <button type="button" onClick={() => mark(r.id, "done")} className={buttonClass("secondary")}>
                Done
              </button>
              <button type="button" onClick={() => mark(r.id, "dismissed")} className={buttonClass("ghost")}>
                Dismiss
              </button>
            </div>
          </li>
        ))}
        {!open.length && <li className="text-sm text-muted">Nothing open. Nice work.</li>}
      </ul>
    </Card>
  );
}
