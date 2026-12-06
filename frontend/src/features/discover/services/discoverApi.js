import * as mock from "@/mocks/api";
import { SAMPLE } from "@/shared/constants/sampleData";
import { api, query } from "@/shared/services/apiClient";

export const getToday = (channelId) => api.get(`/today${query({ channel_id: channelId })}`, () => mock.getToday());
export const getIdea = (id) => api.get(`/ideas/${encodeURIComponent(id)}`, () => mock.getIdea(id));

export const analyzeCompetitors = (body) => api.post("/competitors/analyze", body, SAMPLE.competitors);
export const competitorSnapshots = () => api.get("/competitors/snapshots", []);

export const getCalendar = (weeks = 2, perWeek = 2) =>
  api.get(`/discovery/calendar${query({ weeks, per_week: perWeek })}`, SAMPLE.calendar);
// No region: the backend uses the creator's likely audience and its currency.
export const getRpm = (region, shorts = false) => api.get(`/niche/rpm${query({ region, shorts })}`, SAMPLE.rpm);
export const getDigest = (kind) => api.get(`/niche/digest/${kind}`, { ...SAMPLE.digest, kind });

export const listSources = () => api.get("/niche/sources", SAMPLE.sources);
export const addSource = (body) => api.post("/niche/sources", body, { id: `src_${Date.now()}`, ...body, is_active: true });
export const removeSource = (id) => api.del(`/niche/sources/${encodeURIComponent(id)}`);
