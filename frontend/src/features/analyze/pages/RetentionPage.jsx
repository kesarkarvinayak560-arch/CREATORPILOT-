"use client";

import { Card, PageHeader, buttonClass } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { AnalyzeNav } from "../components/AnalyzeNav";
import { RetentionTimeline } from "../components/RetentionTimeline";
import { jobRetention, scriptRetention } from "../services/analyzeApi";

/** Drop-off map for a script, or for a finished video review by job ID. */
export function RetentionPage() {
  const map = useAsync((input) => (input.jobId ? jobRetention(input.jobId) : scriptRetention({ script: input.script })));

  function submit(e) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const jobId = String(f.get("job") ?? "").trim();
    const script = String(f.get("script") ?? "").trim();
    if (jobId || script.length >= 20) map.run({ jobId, script });
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Drop-off map" subtitle="Where viewers are most likely to leave, why, and how to fix it." />
      <AnalyzeNav />
      <Card>
        <form onSubmit={submit} className="flex flex-col gap-4">
          <textarea name="script" rows={8} placeholder="Paste a script..." className="rounded-xl border border-line bg-surface p-3" />
          <input name="job" placeholder="...or a video review job ID" className="rounded-xl border border-line bg-surface p-3" />
          <div>
            <button disabled={map.loading} className={buttonClass("primary", "lg")}>
              Map drop-off
            </button>
          </div>
        </form>
      </Card>
      <AsyncContent loading={map.loading} error={map.error}>
        {map.data && <RetentionTimeline dropoff={map.data.dropoff} duration={map.data.duration_s} label={map.data.label} />}
      </AsyncContent>
    </div>
  );
}
