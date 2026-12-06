/** Values shared by several features. Keep them in sync with the backend schemas. */

export const FEATURE_ROUTES = {
  analyze: "/analyze",
  scriptCheck: "/analyze/script",
  report: "/analyze/report",
  retention: "/analyze/retention",
  audience: "/analyze/audience",
  packaging: "/packaging",
  discover: "/discover",
  topics: "/discover/topics",
  competitors: "/discover/competitors",
  niche: "/discover/niche",
  repurpose: "/repurpose",
  assistant: "/assistant",
  dashboard: "/assistant/dashboard",
  calendar: "/assistant/calendar",
  growth: "/assistant/growth",
};

/** Backend: schemas.v1.ExportRequest.caption_style */
export const CAPTION_STYLES = [
  { key: "bold", label: "Bold", hint: "Big white words, thick outline" },
  { key: "karaoke", label: "Karaoke", hint: "Each word lights up as it is spoken" },
  { key: "minimal", label: "Minimal", hint: "Small, clean, lower third" },
  { key: "boxed", label: "Boxed", hint: "Text on a dark box, easy to read anywhere" },
];

export const ASPECT_RATIOS = [
  { key: "9:16", label: "9:16", hint: "Shorts, Reels, TikTok" },
  { key: "1:1", label: "1:1", hint: "Feed posts" },
  { key: "16:9", label: "16:9", hint: "Regular YouTube" },
];

export const PLATFORMS = [
  { key: "youtube", label: "YouTube" },
  { key: "youtube_shorts", label: "YouTube Shorts" },
  { key: "instagram", label: "Instagram Reels" },
  { key: "tiktok", label: "TikTok (download)" },
];

export const DIGESTS = [
  { key: "daily", label: "Daily" },
  { key: "weekly", label: "Weekly" },
  { key: "monthly", label: "Monthly" },
];

export const PREDICTED_NOTE =
  "Predicted from content patterns, not real retention. Connect YouTube Analytics to compare with what viewers actually did.";
