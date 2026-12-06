# Business model

## Who pays

Small and mid-size creators (1k-100k subscribers) who publish weekly and want
to grow and earn, starting in India (English, Hindi, Hinglish) and expanding.

## Tiers

| Tier | Price (indicative) | Includes |
|---|---|---|
| Free | Rs 0 | Daily brief, 3 ideas/day, 2 script checks/day, 1 video review/month (up to 10 min), title variants |
| Creator | Rs 499 / month | Unlimited ideas and script checks, 10 video reviews (up to 30 min), repurposing 5 videos, A/B tests, assistant |
| Pro | Rs 1,499 / month | 40 video reviews (up to 2 h), repurposing 25 videos, direct publishing, competitor tracking, Analytics-calibrated scores |
| Agency | Custom | Multiple channels, team seats, exports |

Usage limits are enforced in the backend (`enforce_usage_limits`, rate limit groups).

## Unit economics drivers

- Video review cost is dominated by transcription and frame analysis: capped
  video length on lower tiers, sampled frames rather than every frame.
- LLM calls are cached per prompt and input; offline rules cover failures.
- YouTube API quota is shared, so collection is batched and cached.

## Why creators stay

Every recommendation is measured against what really happened (`outcomes`),
so the product gets sharper for each creator the longer they use it.
