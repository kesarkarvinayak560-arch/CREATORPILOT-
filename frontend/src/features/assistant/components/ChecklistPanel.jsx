"use client";

import { useState } from "react";
import { Card, SectionTitle } from "@/components/ui";

/** Pre-publish checklist; ticks are kept locally for this visit. */
export function ChecklistPanel({ items = [] }) {
  const [done, setDone] = useState({});
  const isDone = (it) => done[it.key] ?? Boolean(it.done ?? it.status === "pass");
  const remaining = items.filter((it) => !isDone(it)).length;
  return (
    <Card>
      <SectionTitle>Before you publish</SectionTitle>
      <p className="mt-1 text-sm text-muted">{remaining ? `${remaining} left` : "All set."}</p>
      <ul className="mt-3 flex flex-col gap-2">
        {items.map((it) => (
          <li key={it.key}>
            <label className="flex items-start gap-3">
              <input
                type="checkbox"
                checked={isDone(it)}
                onChange={(e) => setDone((d) => ({ ...d, [it.key]: e.target.checked }))}
                className="mt-1 size-4"
              />
              <span>
                <span className="font-semibold">{it.label}</span>
                {it.detail && <span className="block text-sm text-muted">{it.detail}</span>}
              </span>
            </label>
          </li>
        ))}
      </ul>
    </Card>
  );
}
