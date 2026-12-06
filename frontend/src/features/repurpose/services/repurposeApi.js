import { getClips, startClips } from "@/lib/api";
import { SAMPLE } from "@/shared/constants/sampleData";
import { api } from "@/shared/services/apiClient";

/** Upload + poll go through the Next.js routes in src/app/api/clips (src/lib/api.ts). */
export { getClips, startClips };

/**
 * Rendered MP4 of one clip, via the same-origin proxy route
 * (src/app/api/clips/[jobId]/[clipId]/[action]) so the session cookie is used.
 */
export const clipMediaUrl = (jobId, clipId, action = "preview") =>
  `/api/clips/${encodeURIComponent(jobId)}/${encodeURIComponent(clipId)}/${action}`;

export const openProject = (jobId) => api.post(`/repurposing/${encodeURIComponent(jobId)}/project`, undefined, SAMPLE.project);
export const getProject = (id) => api.get(`/clip-projects/${encodeURIComponent(id)}`, SAMPLE.project);
export const editClip = (projectId, clipId, changes) =>
  api.patch(`/clip-projects/${encodeURIComponent(projectId)}/clips/${encodeURIComponent(clipId)}`, changes, () => {
    const p = structuredClone(SAMPLE.project);
    p.clips = p.clips.map((c) => (c.id === clipId ? { ...c, ...changes } : c)).filter((c) => !(changes.deleted && c.id === clipId));
    return p;
  });

/** Records which rendered clips were taken; returns their download links. */
export const recordExport = (body) => api.post("/exports", body, { id: "exp_sample", status: "done", clips: [] });

export const publishAccounts = () => api.get("/publish/accounts", SAMPLE.accounts);
export const oauthStart = (provider) => api.get(`/publish/oauth/${provider}/start`, { url: "#" });
export const publish = (body) => api.post("/publish", body, { id: "pub_sample", status: "queued", ...body });
