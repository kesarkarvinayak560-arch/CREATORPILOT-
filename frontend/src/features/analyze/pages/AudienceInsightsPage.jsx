"use client";

import { Card, PageHeader, buttonClass } from "@/components/ui";
import { AsyncContent } from "@/shared/components/AsyncContent";
import { useAsync } from "@/shared/hooks/useAsync";
import { splitLines } from "@/shared/utils/format";
import { AnalyzeNav } from "../components/AnalyzeNav";
import { AudienceSignals } from "../components/AudienceSignals";
import { analyzeAudience } from "../services/analyzeApi";

/** Paste comments (one per line) to see what the audience asks for. */
export function AudienceInsightsPage() {
  const insight = useAsync(analyzeAudience);

  function submit(e) {
    e.preventDefault();
    const comments = splitLines(new FormData(e.currentTarget).get("comments"));
    if (comments.length) insight.run({ comments: comments.slice(0, 2000) });
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader title="Audience insights" subtitle="Questions, requests and interests hiding in your comments." />
      <AnalyzeNav />
      <Card>
        <form onSubmit={submit} className="flex flex-col gap-4">
          <textarea name="comments" rows={10} required placeholder="One comment per line..." className="rounded-xl border border-line bg-surface p-3" />
          <div>
            <button disabled={insight.loading} className={buttonClass("primary", "lg")}>
              {insight.loading ? "Reading comments..." : "Find signals"}
            </button>
          </div>
        </form>
      </Card>
      <AsyncContent loading={insight.loading} error={insight.error}>
        <AudienceSignals result={insight.data} />
      </AsyncContent>
    </div>
  );
}
