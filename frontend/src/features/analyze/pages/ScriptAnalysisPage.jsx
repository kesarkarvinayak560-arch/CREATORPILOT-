"use client";

import { Card, PageHeader, buttonClass } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { AnalyzeNav } from "../components/AnalyzeNav";
import { RetentionTimeline } from "../components/RetentionTimeline";
import { TimestampFeedback } from "../components/TimestampFeedback";
import { VideoScoreCard } from "../components/VideoScoreCard";
import { scriptCheck } from "../services/analyzeApi";

/** Instant pre-production check of a script: cheaper and faster than a video review. */
export function ScriptAnalysisPage() {
  const check = useAsync(scriptCheck);

  function submit(e) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const script = String(f.get("script") ?? "").trim();
    if (script.length < 20) return;
    check.run({ script, title: String(f.get("title") ?? "") || undefined });
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Script check" subtitle="Paste a script before filming. Get the hook, pacing and story checked in seconds." />
      <AnalyzeNav />
      <Card>
        <form onSubmit={submit} className="flex flex-col gap-4">
          <input name="title" placeholder="Working title (optional)" maxLength={300} className="rounded-xl border border-line bg-surface p-3" />
          <textarea name="script" rows={10} minLength={20} required placeholder="Paste your script..." className="rounded-xl border border-line bg-surface p-3" />
          <div>
            <button disabled={check.loading} className={buttonClass("primary", "lg")}>
              {check.loading ? "Checking..." : "Check script"}
            </button>
          </div>
        </form>
      </Card>
      <AsyncContent loading={check.loading} error={check.error}>
        {check.data && (
          <div className="flex flex-col gap-5">
            <VideoScoreCard result={check.data} />
            <TimestampFeedback strengths={check.data.strengths} fixes={check.data.fixes} />
            <RetentionTimeline dropoff={check.data.dropoff} duration={check.data.duration_s} label={check.data.label} />
          </div>
        )}
      </AsyncContent>
    </div>
  );
}
