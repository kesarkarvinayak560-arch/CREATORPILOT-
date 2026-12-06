"use client";

import { useState } from "react";
import { Card, PageHeader, buttonClass } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useCreator } from "@/shared/context/CreatorContext";
import { HookPreview } from "../components/HookPreview";
import { PlatformFitPanel } from "../components/PlatformFitPanel";
import { ThumbnailAnalyzer } from "../components/ThumbnailAnalyzer";
import { TitleVariantList } from "../components/TitleVariantList";
import { VariantComparison } from "../components/VariantComparison";
import { usePackaging } from "../hooks/usePackaging";

/** Titles (10-20 angles), hooks, thumbnail check, platform fit and A/B tests. */
export function PackagingPage() {
  const { profile } = useCreator();
  const { titles, hooks, report, generate, loading } = usePackaging();
  const [selected, setSelected] = useState([]);
  const [topic, setTopic] = useState("");

  function submit(e) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const t = String(f.get("topic") ?? "").trim();
    if (!t) return;
    setTopic(t);
    setSelected([]);
    const keywords = String(f.get("keywords") ?? "")
      .split(",")
      .map((k) => k.trim())
      .filter(Boolean);
    generate({ topic: t, niche: profile?.niche, keywords, thumbnailText: String(f.get("thumb") ?? "") });
  }

  const toggle = (text) => setSelected((s) => (s.includes(text) ? s.filter((x) => x !== text) : [...s, text].slice(-4)));

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Titles and thumbnails" subtitle="Generate options with different angles, then check them before you publish." />
      <Card>
        <form onSubmit={submit} className="grid gap-4 md:grid-cols-[2fr_1fr_1fr_auto] md:items-end">
          <label className="flex flex-col gap-1.5 text-sm font-semibold">
            Topic or script summary
            <input name="topic" required maxLength={300} className="rounded-xl border border-line bg-surface p-3 font-normal" />
          </label>
          <label className="flex flex-col gap-1.5 text-sm font-semibold">
            Keywords
            <input name="keywords" placeholder="goa, budget" className="rounded-xl border border-line bg-surface p-3 font-normal" />
          </label>
          <label className="flex flex-col gap-1.5 text-sm font-semibold">
            Thumbnail text
            <input name="thumb" maxLength={60} className="rounded-xl border border-line bg-surface p-3 font-normal" />
          </label>
          <button disabled={loading} className={buttonClass("primary", "lg")}>
            {loading ? "Generating..." : "Generate"}
          </button>
        </form>
      </Card>
      <AsyncContent loading={titles.loading} error={titles.error}>
        <div className="grid gap-5 xl:grid-cols-[3fr_2fr]">
          <div className="flex flex-col gap-5">
            <TitleVariantList data={titles.data} selected={selected} onToggle={toggle} />
            <HookPreview data={hooks.data} />
          </div>
          <div className="flex flex-col gap-5">
            {report.data && <VariantComparison report={report.data} selected={selected} />}
            <PlatformFitPanel fit={report.data?.platform_fit} />
          </div>
        </div>
      </AsyncContent>
      <ThumbnailAnalyzer title={selected[0] ?? topic} />
    </div>
  );
}
