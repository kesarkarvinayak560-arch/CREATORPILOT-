"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState } from "react";
import { EmptyState, ErrorState } from "@/components/states";
import { PageHeader, buttonClass } from "@/components/ui";
import { FEATURE_ROUTES } from "@/shared/constants";
import { useAsync } from "@/shared/hooks/useAsync";
import { usePolling } from "@/shared/hooks/usePolling";
import { errorMessage } from "@/shared/utils/format";
import { AnalysisProgress } from "../components/AnalysisProgress";
import { AnalyzeNav } from "../components/AnalyzeNav";
import { PredictionAccuracyPanel } from "../components/PredictionAccuracyPanel";
import { RecommendationPanel } from "../components/RecommendationPanel";
import { RetentionTimeline } from "../components/RetentionTimeline";
import { TimestampFeedback } from "../components/TimestampFeedback";
import { TranscriptPanel } from "../components/TranscriptPanel";
import { VideoScoreCard } from "../components/VideoScoreCard";
import { getAnalysis, recommendationsFromAnalysis, videoOutcomes } from "../services/analyzeApi";

/** Full report for one review job: `/analyze/report?job=<id>`. */
export function VideoReportPage() {
  const jobId = useSearchParams().get("job");
  const { data, error } = usePolling(getAnalysis, jobId);
  const recs = useAsync(recommendationsFromAnalysis);
  const [outcomeVersion, setOutcomeVersion] = useState(0);
  const videoId = data?.video_id ?? null;
  const outcomes = useAsync(videoOutcomes, { immediate: Boolean(videoId), args: [videoId, outcomeVersion] });

  if (!jobId) {
    return (
      <EmptyState title="No report selected">
        <Link href={FEATURE_ROUTES.analyze} className={buttonClass("primary")}>
          Analyse a video
        </Link>
      </EmptyState>
    );
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader
        title="Video report"
        action={
          data?.status === "done" && (
            <button type="button" onClick={() => recs.run(jobId)} disabled={recs.loading} className={buttonClass("secondary")}>
              {recs.loading ? "Saving..." : "Save as recommendations"}
            </button>
          )
        }
      />
      <AnalyzeNav />
      {error && <ErrorState message={errorMessage(error)} />}
      {data?.status === "failed" && <ErrorState message={data.error ?? "Processing failed."} />}
      <AnalysisProgress status={data?.status ?? "queued"} progress={data?.progress} />
      {data?.status === "done" && (
        <div className="flex flex-col gap-5">
          <VideoScoreCard result={data} />
          <TimestampFeedback strengths={data.strengths} fixes={data.fixes} />
          <RetentionTimeline dropoff={data.dropoff} duration={data.duration_s} />
          <TranscriptPanel segments={data.transcript} highlights={data.fixes} />
          {recs.data && <RecommendationPanel items={recs.data} />}
          {recs.error && <ErrorState message={errorMessage(recs.error)} />}
          <PredictionAccuracyPanel videoId={videoId} outcomes={outcomes.data} onRecorded={() => setOutcomeVersion((v) => v + 1)} />
        </div>
      )}
    </div>
  );
}
