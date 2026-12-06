"use client";

import { useState } from "react";
import { Card, PageHeader, Pill, buttonClass } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { AssistantNav } from "../components/AssistantNav";
import { ContentKitCard } from "../components/ContentKitCard";
import { getCalendar, getContentKit } from "../services/assistantApi";

function weekOf(dateStr) {
  const d = new Date(`${dateStr}T00:00:00`);
  const monday = new Date(d);
  monday.setDate(d.getDate() - ((d.getDay() + 6) % 7));
  return monday.toISOString().slice(0, 10);
}

/** Suggested calendar: long videos on the best days, Shorts cut from each one. */
export function ContentCalendarPage() {
  const [weeks, setWeeks] = useState(4);
  const cal = useAsync(getCalendar, { immediate: true, args: [weeks, 2] });
  const kit = useAsync(getContentKit);
  const groups = {};
  (cal.data?.items ?? []).forEach((it) => {
    (groups[weekOf(it.date)] ??= []).push(it);
  });

  return (
    <div className="flex flex-col gap-7">
      <PageHeader
        title="Content calendar"
        action={
          <label className="flex items-center gap-2 text-sm font-semibold">
            Weeks
            <select value={weeks} onChange={(e) => setWeeks(Number(e.target.value))} className="rounded-xl border border-line bg-surface p-2">
              {[2, 4, 6].map((w) => (
                <option key={w} value={w}>
                  {w}
                </option>
              ))}
            </select>
          </label>
        }
      />
      <AssistantNav />
      <AsyncContent loading={cal.loading} error={cal.error} onRetry={() => cal.run(weeks, 2)}>
        <div className="grid gap-5 xl:grid-cols-[3fr_2fr]">
          <div className="flex flex-col gap-4">
            {Object.entries(groups).map(([week, items]) => (
              <Card key={week}>
                <h2 className="font-display text-lg font-extrabold">Week of {week}</h2>
                <ul className="mt-3 flex flex-col gap-2">
                  {items.map((it, i) => (
                    <li key={i} className="flex flex-wrap items-center gap-3">
                      <span className="w-24 text-sm text-muted">{it.date}</span>
                      <Pill tone={it.format === "short" ? "highlight" : "neutral"}>{it.format}</Pill>
                      <span className="flex-1 font-semibold">{it.title}</span>
                      {it.idea_id && it.format !== "short" && (
                        <button type="button" onClick={() => kit.run(it.idea_id)} className={buttonClass("ghost")}>
                          Content kit
                        </button>
                      )}
                    </li>
                  ))}
                </ul>
              </Card>
            ))}
            {!Object.keys(groups).length && <p className="text-muted">No ideas to schedule yet. Connect a channel first.</p>}
          </div>
          <AsyncContent loading={kit.loading} error={kit.error}>
            <ContentKitCard kit={kit.data} />
          </AsyncContent>
        </div>
      </AsyncContent>
    </div>
  );
}
