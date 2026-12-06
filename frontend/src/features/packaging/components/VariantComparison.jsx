"use client";

import { useState } from "react";
import { Card, Pill, SectionTitle, buttonClass } from "@/components/ui";
import { errorMessage, pct } from "@/shared/utils/format";
import { createExperiment } from "../services/packagingApi";

/** Side-by-side ranking of the chosen titles, and a one-click A/B test. */
export function VariantComparison({ report, selected = [] }) {
  const [experiment, setExperiment] = useState(null);
  const [error, setError] = useState(null);
  const ranked = [...(report?.titles ?? [])].sort((a, b) => b.score - a.score);

  async function startTest() {
    setError(null);
    try {
      setExperiment(await createExperiment({ name: `Title test: ${selected[0].slice(0, 60)}`, kind: "title", variants: selected }));
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <Card>
      <SectionTitle>Compare</SectionTitle>
      {report?.alignment && (
        <p className="mt-1 text-sm text-muted">
          Title and thumbnail alignment: {pct(report.alignment.score)}. {report.alignment.notes?.[0] ?? ""}
        </p>
      )}
      <ol className="mt-4 flex flex-col gap-3">
        {ranked.map((t, i) => (
          <li key={t.text} className="flex items-start gap-3">
            <span className="w-6 font-display text-xl font-extrabold">{i + 1}</span>
            <div className="flex-1">
              <div className="font-semibold">{t.text}</div>
              {t.notes?.[0] && <div className="text-sm text-muted">{t.notes[0]}</div>}
            </div>
            <Pill tone={i === 0 ? "good" : "neutral"}>{t.score}</Pill>
          </li>
        ))}
      </ol>
      <div className="mt-5 flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={startTest}
          disabled={selected.length < 2 || selected.length > 4}
          className={buttonClass("primary")}
        >
          A/B test {selected.length || ""} selected
        </button>
        <span className="text-sm text-muted">Pick 2-4 titles above.</span>
      </div>
      {experiment && <p className="mt-3 text-sm font-semibold text-good">Experiment {experiment.id} created.</p>}
      {error && <p role="alert" className="mt-3 text-sm text-bad">{error}</p>}
    </Card>
  );
}
