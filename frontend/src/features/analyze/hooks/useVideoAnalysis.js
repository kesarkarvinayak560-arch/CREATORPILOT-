"use client";

import { useJob } from "@/lib/useJob";
import { getAnalysis, startAnalysis } from "../services/analyzeApi";

/** Start a video or script review and poll it until the report is ready. */
export function useVideoAnalysis() {
  return useJob(startAnalysis, getAnalysis);
}
