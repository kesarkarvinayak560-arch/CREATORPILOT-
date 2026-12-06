# Data sources and terms

| Source | Used for | Access | Terms that shape the design |
|---|---|---|---|
| YouTube Data API v3 | Channel stats, recent uploads, search, comments | API key / OAuth | Daily quota (10,000 units by default): heavy caching (`CacheAndQuotaStore`), quota accounting (`quota_manager.py`), search used sparingly. Cached API data is refreshed or deleted within 30 days. No downloading of videos: repurposing is upload-first. |
| YouTube Analytics API | Real CTR, retention curves, RPM | OAuth (creator consent) | Only for the connected creator's own channel; tokens stored encrypted (Fernet) and deletable via `/publish/accounts/{id}` and `/privacy/erase`. |
| YouTube upload (Data API `videos.insert`) | Publishing Shorts | OAuth `youtube.upload` | Creator reviews every clip before publishing; scheduled posts use `publishAt`. |
| YouTube autocomplete | Demand signal | Public endpoint | Unofficial: treated as a directional signal only, cached, rate limited. |
| Google Trends | Rising topics | Public (unofficial) | No official API: best-effort, cached, failures fall back to other signals. |
| RSS feeds / NewsAPI | Niche news feed | Feed URLs / API key | Links back to the source; headlines and short snippets only. |
| Instagram Graph API | Publishing Reels | Meta app review, OAuth | Media fetched by Meta from `PUBLIC_MEDIA_BASE_URL`; webhooks verified by `X-Hub-Signature-256`. |
| TikTok | - | - | No direct posting: export and upload by hand. |
| Anthropic API | Title/hook/kit generation, assistant answers | API key or `ant auth login` | Optional: with `LLM_PROVIDER=offline` everything falls back to rules. Only the minimum context is sent. |

Every external datum stored is recorded in `data_source_records` with its
source, URL, fetch time and expiry, so it can be audited and purged.
