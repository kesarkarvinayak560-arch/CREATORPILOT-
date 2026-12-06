/**
 * Sample responses used when NEXT_PUBLIC_USE_MOCKS=true, shaped exactly like
 * the backend replies so every screen can be built and demoed without a server.
 */

const breakdown = [
  { key: "hook", label: "Hook", score: 82, note: "Opens with a question in the first 3 seconds." },
  { key: "pacing", label: "Pacing and structure", score: 64, note: "The middle section repeats the same point." },
  { key: "packaging", label: "Packaging fit", score: 71, note: "Title promise is paid off at 2:10." },
  { key: "demand", label: "Topic demand", score: 77, note: "Searches for this topic are rising in your niche." },
  { key: "quality", label: "Audio and visual quality", score: 69, note: "Audio is clear; a few long static shots." },
];

export const SAMPLE = {
  scriptCheck: {
    overall_score: 72,
    score_label: "Good potential",
    label: "predicted",
    duration_s: 95,
    word_count: 240,
    breakdown,
    strengths: [
      { at_s: 0, time: "0:00", text: "Opens with a curiosity question." },
      { at_s: 42, time: "0:42", text: "Clear step-by-step structure." },
    ],
    fixes: [
      { at_s: 8, text: "Intro runs long before the main point. Cut to the first tip by 0:15.", priority: 1 },
      { at_s: 61, text: "Second tip repeats the first. Merge them or add a new example.", priority: 2 },
      { at_s: 90, text: "No clear takeaway. Close with a one-line summary.", priority: 3 },
    ],
    top_fixes: [],
    dropoff: [
      { start_s: 0, end_s: 15, risk: "medium", reason: "Slow intro", fix: "Start with the payoff, then explain." },
      { start_s: 15, end_s: 55, risk: "low", reason: "Steady pacing", fix: null },
      { start_s: 55, end_s: 75, risk: "high", reason: "Repeated explanation", fix: "Cut 15 seconds here." },
      { start_s: 75, end_s: 95, risk: "low", reason: "Payoff delivered", fix: null },
    ],
  },
  titles: {
    source: "rules",
    label: "quality check, not a CTR forecast",
    titles: [
      { text: "I Tried Goa on Rs 5,000 (Here's What Worked)", angle: "curiosity", score: 91, checks: [] },
      { text: "7 Goa Money Mistakes Everyone Makes", angle: "numbers", score: 88, checks: [] },
      { text: "Is Goa Still Cheap in 2026?", angle: "question", score: 84, checks: [] },
      { text: "Stop Booking Goa Hotels Like This", angle: "contrarian", score: 80, checks: [] },
      { text: "How to Do Goa on a Student Budget", angle: "benefit", score: 78, checks: [] },
    ],
  },
  hooks: {
    source: "rules",
    hooks: [
      { text: "Most people overspend in Goa by day two. Here's how not to.", style: "statement" },
      { text: "What if your whole Goa trip cost less than one flight?", style: "question" },
      { text: "I spent Rs 5,000 in Goa. This is the receipt.", style: "story" },
    ],
  },
  packaging: {
    module: "packaging",
    label: "quality check",
    titles: [
      { text: "Goa on Rs 5,000", angle: "statement", score: 71, notes: ["Add a curiosity gap: a why, a how, or a surprising claim."] },
      { text: "I Tried Goa on Rs 5,000 (Here's What Worked)", angle: "curiosity", score: 91, notes: [] },
    ],
    alignment: { score: 0.78, text_overlap: 0.4, topic_match: 0.9, notes: ["Thumbnail text repeats the title. Use it to add a second hook."] },
    platform_fit: { youtube: 84, youtube_shorts: 62, instagram: 58, tiktok: 55 },
  },
  audience: {
    module: "audience",
    comment_count: 3,
    sentiment: 0.42,
    segments: [{ name: "Budget travellers", share: 0.6, signals: ["cost", "cheap", "train"] }],
    interests: ["train travel", "hostels", "street food"],
    questions: ["How much did the train cost?"],
    requests: ["Please do Kerala next"],
    format_preferences: { mentions: { longer: 1 }, median_views_by_length: {} },
    engagement: null,
    disengagement: [],
  },
  competitors: {
    module: "competitor",
    creator: { name: "You", subscribers: 12000, median_views: 3400, uploads_per_week: 1, views_per_subscriber: 0.28 },
    competitors: [
      { name: "Wander Cheap", subscribers: 54000, median_views: 21000, uploads_per_week: 2, views_per_subscriber: 0.39, last_upload_days: 3 },
      { name: "Backpack Bharat", subscribers: 8000, median_views: 15000, uploads_per_week: 1.5, views_per_subscriber: 1.9, last_upload_days: 6 },
    ],
    benchmark: {},
    patterns: [{ pattern: "Numbers in title", lift: 1.6, examples: ["7 Goa mistakes"] }],
    publishing: { by_day: [{ day: "Fri", count: 5, lift: 1.4 }, { day: "Tue", count: 3, lift: 1.1 }], best_hours: [18, 19], by_hour: [] },
    gaps: [{ topic: "Goa monsoon travel", demand: 0.8, supply: 0.2, why: "Rising searches, only 2 videos this year." }],
    breakouts: [{ title: "Goa in Rs 3000", channel_title: "Backpack Bharat", views: 41000, multiple: 5.1 }],
  },
  today: { ideas: [], news: [], channel: null },
  calendar: {
    weeks: 2,
    items: [
      { date: "2026-12-08", format: "long", title: "Goa monsoon on a budget", idea_id: "i1" },
      { date: "2026-12-09", format: "short", title: "Goa monsoon on a budget (Short)", idea_id: "i1" },
      { date: "2026-12-11", format: "long", title: "Hostel vs homestay in Goa", idea_id: "i2" },
    ],
  },
  growth: {
    uploads_per_week_now: 0.5,
    uploads_per_week_target: 1,
    focus: ["Post on a fixed day each week", "Test two titles on every upload"],
    weeks: [
      { week: 1, long_videos: 1, shorts: 2, topics: ["Goa monsoon on a budget"], experiment: "Title A/B test on the first upload" },
      { week: 2, long_videos: 1, shorts: 2, topics: ["Hostel vs homestay"], experiment: "Hook in the first 3 seconds" },
    ],
    review: "Check results after week 2 and keep the format that beat your median.",
  },
  rpm: { low: 0.6, mid: 1.1, high: 2.0, currency: "USD", basis: "niche benchmark", matched_niche: "travel", confidence: 0.4, earning_signal: 0.4, label: "estimate" },
  digest: { kind: "daily", sections: ["breaking", "rising", "ideas"], headline: "3 ideas worth making today", items: [] },
  postingTime: { day: "Fri", hour: 18, timezone: "local", basis: "niche default", alternatives: [{ day: "Tue", hour: 19 }] },
  checklist: [
    { key: "hook", label: "Hook lands in the first 5 seconds", done: true },
    { key: "captions", label: "Captions uploaded", done: false },
    { key: "chapters", label: "Chapters in the description", done: false },
    { key: "end_screen", label: "End screen points to the next video", done: false },
  ],
  assistantReply: {
    conversation_id: "cnv_sample",
    answer: "Post the Goa monsoon video on Friday at 6 pm. Searches are rising and only two channels covered it this year. Follow it with two Shorts cut from the train section.",
    citations: [{ id: "idea:i1", title: "Goa monsoon on a budget" }],
    source: "sample",
  },
  conversations: [],
  recommendations: [
    { id: "rec_1", module: "content", kind: "fix", text: "Cut the intro to 15 seconds", why: "Viewers are likely to leave at 0:12.", priority: 0.9, at_s: 8, status: "open" },
    { id: "rec_2", module: "packaging", kind: "title", text: "Use the curiosity title", why: "Scored 91 vs 71 for the current one.", priority: 0.7, at_s: null, status: "open" },
  ],
  insights: [],
  outcomes: { observations: [], comparison: null },
  project: {
    id: "cpj_sample",
    job_id: "job_sample",
    aspect_ratio: "9:16",
    status: "review",
    clips: [
      { id: "c1", start_s: 62, end_s: 98, title: "The Rs 200 train trick", hook: "Nobody tells you this about Goa trains", hashtags: ["#goa", "#budgettravel"], score: 88, rendering_status: "ready" },
      { id: "c2", start_s: 210, end_s: 245, title: "Where locals actually eat", hook: "Skip the beach shacks", hashtags: ["#goafood"], score: 79, rendering_status: "ready" },
    ],
  },
  accounts: [],
  experiments: [],
  sources: [],
  profile: { name: "Sample Creator", niche: "Budget travel", language: "English", goal: "grow", platforms: ["youtube"] },
};
