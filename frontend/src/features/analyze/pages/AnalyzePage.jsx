"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { ErrorState } from "@/components/states";
import { Card, PageHeader } from "@/components/ui";
import { FEATURE_ROUTES } from "@/shared/constants";
import { errorMessage } from "@/shared/utils/format";
import { AnalyzeNav } from "../components/AnalyzeNav";
import { VideoUploader } from "../components/VideoUploader";
import { startAnalysis } from "../services/analyzeApi";

/** Upload a draft, then jump to its report page, which polls the job. */
export function AnalyzePage() {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  async function submit(form) {
    setBusy(true);
    setError(null);
    try {
      const { id } = await startAnalysis(form);
      router.push(`${FEATURE_ROUTES.report}?job=${encodeURIComponent(id)}`);
    } catch (err) {
      setError(errorMessage(err, "Couldn't start the review."));
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col gap-7">
      <PageHeader
        title="Analyse a video"
        subtitle="Virality potential with its breakdown, timestamped review, top fixes and a predicted drop-off map."
      />
      <AnalyzeNav />
      <Card>
        <VideoUploader onSubmit={submit} busy={busy} />
      </Card>
      {error && <ErrorState message={error} />}
    </div>
  );
}
