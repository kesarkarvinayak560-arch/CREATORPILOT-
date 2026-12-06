"use client";

import { useState } from "react";
import { Card, PageHeader, SectionTitle, buttonClass } from "@/components/ui";
import { formatMoney } from "@/lib/format";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { MetricTile } from "@/shared/components/MetricTile";
import { DIGESTS } from "@/shared/constants";
import { useAsync } from "@/shared/hooks/useAsync";
import { humanize, pct } from "@/shared/utils/format";
import { DiscoverNav } from "../components/DiscoverNav";
import { addSource, getDigest, getRpm, listSources, removeSource } from "../services/discoverApi";

function DigestBody({ data }) {
  if (!data) return null;
  const entries = Object.entries(data).filter(([k]) => !["kind", "sections"].includes(k));
  return (
    <dl className="mt-3 flex flex-col gap-3 text-sm">
      {entries.map(([k, v]) => (
        <div key={k}>
          <dt className="font-semibold">{humanize(k)}</dt>
          <dd className="text-muted">
            {Array.isArray(v)
              ? v.map((x) => (typeof x === "object" ? x.title ?? x.text ?? JSON.stringify(x) : String(x))).join(" / ") || "-"
              : typeof v === "object" && v
                ? JSON.stringify(v)
                : String(v)}
          </dd>
        </div>
      ))}
    </dl>
  );
}

/** Daily / weekly / monthly niche view, RPM range, and the creator's feeds. */
export function NicheDashboardPage() {
  const [kind, setKind] = useState("daily");
  const digest = useAsync(getDigest, { immediate: true, args: [kind] });
  const rpm = useAsync(getRpm, { immediate: true, args: [] });
  const sources = useAsync(listSources, { immediate: true, args: [] });

  async function add(e) {
    e.preventDefault();
    const form = e.currentTarget;
    const f = new FormData(form);
    await addSource({ kind: String(f.get("kind")), url: String(f.get("url")), label: String(f.get("label") || "") || undefined });
    form.reset();
    sources.run();
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Niche dashboard" subtitle="Breaking news, rising searches and earnings for your niche." />
      <DiscoverNav />
      {rpm.data && (
        <div className="grid gap-4 sm:grid-cols-3">
          <MetricTile label="RPM low" value={formatMoney(rpm.data.low, rpm.data.currency)} />
          <MetricTile label="RPM typical" value={formatMoney(rpm.data.mid, rpm.data.currency)} />
          <MetricTile label="RPM high" value={formatMoney(rpm.data.high, rpm.data.currency)} hint={`confidence ${pct(rpm.data.confidence)}; sharper once Analytics is connected`} />
        </div>
      )}
      <Card>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <SectionTitle>{humanize(kind)} digest</SectionTitle>
          <div className="flex gap-2">
            {DIGESTS.map((d) => (
              <button
                key={d.key}
                type="button"
                onClick={() => {
                  setKind(d.key);
                }}
                className={buttonClass(kind === d.key ? "primary" : "ghost")}
              >
                {d.label}
              </button>
            ))}
          </div>
        </div>
        <AsyncContent loading={digest.loading} error={digest.error}>
          <DigestBody data={digest.data} />
        </AsyncContent>
      </Card>
      <Card>
        <SectionTitle>Your sources</SectionTitle>
        <ul className="mt-3 flex flex-col gap-2 text-sm">
          {(sources.data ?? []).map((s) => (
            <li key={s.id} className="flex items-center justify-between gap-3">
              <span>
                <span className="font-semibold">{s.label || s.url}</span> <span className="text-muted">({s.kind})</span>
              </span>
              <button
                type="button"
                onClick={async () => {
                  await removeSource(s.id);
                  sources.run();
                }}
                className={buttonClass("ghost")}
              >
                Remove
              </button>
            </li>
          ))}
          {!sources.data?.length && <li className="text-muted">No custom feeds yet.</li>}
        </ul>
        <form onSubmit={add} className="mt-4 grid gap-3 sm:grid-cols-[auto_2fr_1fr_auto]">
          <select name="kind" className="rounded-xl border border-line bg-surface p-2.5">
            <option value="rss">RSS feed</option>
            <option value="news_query">News search</option>
            <option value="channel">YouTube channel</option>
          </select>
          <input name="url" required placeholder="https://... or search words" className="rounded-xl border border-line bg-surface p-2.5" />
          <input name="label" placeholder="Label" className="rounded-xl border border-line bg-surface p-2.5" />
          <button className={buttonClass("secondary")}>Add</button>
        </form>
      </Card>
    </div>
  );
}
