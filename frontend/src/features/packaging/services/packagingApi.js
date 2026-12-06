import { checkThumbnail } from "@/lib/api";
import { SAMPLE } from "@/shared/constants/sampleData";
import { api } from "@/shared/services/apiClient";

export { checkThumbnail };

export const titleVariants = (body) => api.post("/packaging/titles", body, SAMPLE.titles);
export const hookVariants = (body) => api.post("/packaging/hooks", body, SAMPLE.hooks);
export const packagingReport = (body) => api.post("/packaging/report", body, SAMPLE.packaging);

export const createExperiment = (body) =>
  api.post("/experiments", body, () => ({
    id: "exp_sample",
    status: "draft",
    ...body,
    variants: body.variants.map((label, i) => ({ key: String.fromCharCode(65 + i), label })),
  }));
export const listExperiments = () => api.get("/experiments", SAMPLE.experiments);
export const getExperiment = (id) => api.get(`/experiments/${encodeURIComponent(id)}`, {});
