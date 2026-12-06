import { getAnalysis, startAnalysis } from "@/lib/api";
import { SAMPLE } from "@/shared/constants/sampleData";
import { api } from "@/shared/services/apiClient";

/** Video review (job based) reuses src/lib/api.ts so mocks keep working. */
export { getAnalysis, startAnalysis };

export const scriptCheck = (body) => api.post("/analysis/script-check", body, SAMPLE.scriptCheck);

export const scriptRetention = (body) =>
  api.post("/retention/script", body, {
    label: "predicted",
    duration_s: SAMPLE.scriptCheck.duration_s,
    dropoff: SAMPLE.scriptCheck.dropoff,
  });

export const jobRetention = (jobId) =>
  api.get(`/retention/${encodeURIComponent(jobId)}`, {
    job_id: jobId,
    status: "done",
    label: "predicted",
    duration_s: SAMPLE.scriptCheck.duration_s,
    dropoff: SAMPLE.scriptCheck.dropoff,
  });

export const analyzeAudience = (body) => api.post("/audience/analyze", body, SAMPLE.audience);
export const listInsights = () => api.get("/audience/insights", SAMPLE.insights);

export const videoOutcomes = (videoId) => api.get(`/outcomes/${encodeURIComponent(videoId)}`, SAMPLE.outcomes);
export const recordOutcome = (body) => api.post("/outcomes", body, { id: "obs_sample", ...body });

export const listRecommendations = (params = "") => api.get(`/recommendations${params}`, SAMPLE.recommendations);
export const recommendationsFromAnalysis = (jobId) =>
  api.post(`/recommendations/from-analysis/${encodeURIComponent(jobId)}`, undefined, SAMPLE.recommendations);
export const updateRecommendation = (id, status) =>
  api.patch(`/recommendations/${encodeURIComponent(id)}`, { status }, { id, status });

export const listPredictions = (videoId) =>
  api.get(`/predictions${videoId ? `?video_id=${encodeURIComponent(videoId)}` : ""}`, []);
