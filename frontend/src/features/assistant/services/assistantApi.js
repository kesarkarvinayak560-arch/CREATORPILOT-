import * as mock from "@/mocks/api";
import { SAMPLE } from "@/shared/constants/sampleData";
import { api, query } from "@/shared/services/apiClient";

export const ask = (question, conversationId) =>
  api.post("/assistant/ask", { question, conversation_id: conversationId || undefined }, SAMPLE.assistantReply);
export const listConversations = () => api.get("/assistant/conversations", SAMPLE.conversations);
export const getConversation = (id) => api.get(`/assistant/conversations/${encodeURIComponent(id)}`, { id, messages: [] });

export const getGrowthPlan = () => api.get("/growth-plan", SAMPLE.growth);
export const getPostingTime = (region = "US", utcOffsetMinutes = -new Date().getTimezoneOffset()) =>
  api.get(`/growth-plan/posting-time${query({ region, utc_offset_minutes: utcOffsetMinutes })}`, SAMPLE.postingTime);
export const getChecklist = (body) => api.post("/growth-plan/checklist", body, SAMPLE.checklist);

export const getCalendar = (weeks = 4, perWeek = 2) =>
  api.get(`/discovery/calendar${query({ weeks, per_week: perWeek })}`, SAMPLE.calendar);
export const getContentKit = (ideaId) => api.post(`/ideas/${encodeURIComponent(ideaId)}/kit`, undefined, () => mock.getContentKit(ideaId));
export const getToday = () => api.get("/today", () => mock.getToday());
export const getDigest = (kind) => api.get(`/niche/digest/${kind}`, { ...SAMPLE.digest, kind });
export const getOverview = () => api.get("/analytics/overview", { baselines: [] });
export const getRecommendations = () => api.get("/recommendations", SAMPLE.recommendations);
