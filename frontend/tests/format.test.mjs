// Unit tests for the pure helpers in src/shared/utils. Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { clampScore, compact, formatTime, humanize, pct, riskTone, scoreTone, splitLines } from "../src/shared/utils/format.js";

test("formatTime", () => {
  assert.equal(formatTime(0), "0:00");
  assert.equal(formatTime(75), "1:15");
  assert.equal(formatTime(3725), "1:02:05");
  assert.equal(formatTime(-4), "0:00");
});

test("scores are clamped and toned", () => {
  assert.equal(clampScore(140), 100);
  assert.equal(clampScore("x"), 0);
  assert.equal(scoreTone(80), "good");
  assert.equal(scoreTone(60), "warn");
  assert.equal(scoreTone(10), "bad");
  assert.equal(riskTone("high"), "bad");
  assert.equal(riskTone("unknown"), "neutral");
});

test("number formatting", () => {
  assert.equal(pct(0.256), "26%");
  assert.equal(pct(Number.NaN), "-");
  assert.equal(compact(1530), "1.5K");
  assert.equal(compact(2_400_000), "2.4M");
});

test("text helpers", () => {
  assert.equal(humanize("youtube_shorts"), "Youtube shorts");
  assert.deepEqual(splitLines(" a \n\n b\r\nc "), ["a", "b", "c"]);
});
