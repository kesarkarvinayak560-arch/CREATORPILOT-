/** Pure helpers (no imports) so they can be unit-tested with `node --test`. */

export function formatTime(totalSeconds) {
  const s = Math.max(0, Math.round(Number(totalSeconds) || 0));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${sec}` : `${m}:${sec}`;
}

export function clampScore(value) {
  const n = Math.round(Number(value) || 0);
  return Math.min(100, Math.max(0, n));
}

/** Pill tone for a 0-100 score. */
export function scoreTone(score) {
  const s = clampScore(score);
  if (s >= 75) return "good";
  if (s >= 50) return "warn";
  return "bad";
}

/** Pill tone for a drop-off risk. */
export function riskTone(risk) {
  return { high: "bad", medium: "warn", low: "good" }[risk] ?? "neutral";
}

export function pct(fraction, digits = 0) {
  const n = Number(fraction);
  if (!Number.isFinite(n)) return "-";
  return `${(n * 100).toFixed(digits)}%`;
}

export function compact(n) {
  const v = Number(n) || 0;
  if (v >= 1e6) return `${(v / 1e6).toFixed(1)}M`;
  if (v >= 1e3) return `${(v / 1e3).toFixed(1)}K`;
  return String(Math.round(v));
}

export function humanize(key) {
  return String(key ?? "")
    .replace(/[_-]+/g, " ")
    .replace(/^\w/, (c) => c.toUpperCase());
}

/** "comment one\ncomment two" -> ["comment one", "comment two"] */
export function splitLines(text) {
  return String(text ?? "")
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean);
}

export function errorMessage(err, fallback = "Something went wrong. Try again.") {
  return err && typeof err.message === "string" && err.message ? err.message : fallback;
}
