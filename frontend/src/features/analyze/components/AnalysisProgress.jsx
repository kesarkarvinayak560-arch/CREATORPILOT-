import { ProgressBar } from "@/components/states";

const LABELS = {
  queued: "Waiting for a worker...",
  processing: "Transcribing, sampling frames and scoring...",
  done: "Done",
  failed: "Failed",
};

export function AnalysisProgress({ status, progress = 0 }) {
  if (!status || status === "done") return null;
  return <ProgressBar value={Math.round((progress || 0) * 100)} label={LABELS[status] ?? status} />;
}
