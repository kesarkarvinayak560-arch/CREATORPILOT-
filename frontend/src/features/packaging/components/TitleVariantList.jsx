"use client";

import { CopyButton } from "@/components/CopyButton";
import { Card, Pill, SectionTitle } from "@/components/ui";
import { humanize, scoreTone } from "@/shared/utils/format";

/** Scored titles, each with a different angle. Pick up to four to A/B test. */
export function TitleVariantList({ data, selected = [], onToggle }) {
  if (!data?.titles?.length) return null;
  return (
    <Card>
      <SectionTitle>Title options</SectionTitle>
      <p className="mt-1 text-sm text-muted">A quality check and better options, not a guaranteed click-through rate.</p>
      <ul className="mt-4 flex flex-col gap-3">
        {data.titles.map((t) => {
          const checked = selected.includes(t.text);
          return (
            <li key={t.text} className="flex items-start gap-3">
              {onToggle && (
                <input
                  type="checkbox"
                  aria-label={`Select ${t.text}`}
                  checked={checked}
                  onChange={() => onToggle(t.text)}
                  className="mt-1.5 size-4"
                />
              )}
              <div className="flex-1">
                <div className="font-semibold">{t.text}</div>
                <div className="mt-1 flex flex-wrap gap-2">
                  <Pill>{humanize(t.angle)}</Pill>
                  {(t.checks ?? [])
                    .filter((c) => c.status !== "pass")
                    .slice(0, 2)
                    .map((c) => (
                      <span key={c.key} className="text-[13px] text-muted">
                        {c.detail}
                      </span>
                    ))}
                </div>
              </div>
              <Pill tone={scoreTone(t.score)}>{t.score}</Pill>
              <CopyButton text={t.text} />
            </li>
          );
        })}
      </ul>
    </Card>
  );
}
