# Module responsibilities

Ownership follows the CIOS functional specification (M1-M4).

| Area | Path | Owner | Responsibility |
|---|---|---|---|
| Feature extraction | `ai-engine/` | M1 | Transcription, VAD, frame sampling, audio/visual features, thumbnail features |
| Scoring and ML | `ml-engine/`, `intelligence/module_05_*` | M2 | Models (performance, demand, suitability, retention, quality, clip scoring), registry, backtests, creator baselines |
| Content intelligence | `intelligence/module_01_content_intelligence` | M2 | Script, hook, pacing, story, audio/visual interpretation, timestamped review |
| Audience intelligence | `intelligence/module_02_audience_intelligence` | M2 | Comment interpretation, segments, interests, format preferences, disengagement |
| Competitor intelligence | `intelligence/module_03_competitor_intelligence` | M2 | Public channel stats, patterns, benchmarks, gaps, publishing times, small-creator traction |
| Packaging intelligence | `intelligence/module_04_packaging_intelligence` | M2 | Title analysis and variants, mobile readability, contrast, title/thumbnail alignment, platform fit |
| Repurposing | `intelligence/module_06_content_repurposing` | M2/M3 | Segment finding, clip scoring and planning, caption timing and styles, reframing (MP4 rendering: `backend/app/services/clip_renderer.py`) |
| Creator radar | `intelligence/module_07_creator_radar` | M2 | Trends, autocomplete, topic discovery, niche news, RPM, digests |
| Creator assistant | `intelligence/module_08_creator_assistant` | M4 | Retrieval, context building, summaries, calendar, content kit, assistant answers |
| Recommendations | `recommendation-engine/` | M2/M4 | Rules and ranking (M2); generation, planning and explanations (M4) |
| LLM gateway | `llm_gateway/` | M4 | Prompt files, provider routing (Anthropic or offline), JSON validation, caching, usage |
| Backend | `backend/app` | M3 | API (`api/v1`), services, repositories, orchestration, workers, integrations |
| Shared contracts | `shared/contracts` | M3 | Pydantic models, enums, events, JSON schemas, fixtures |
| Data platform | `data-platform/` | M3 | Cache, object storage, job events |
| Infrastructure | `infrastructure/` | M3 | Dockerfiles, Postgres/Redis config, monitoring, deployment overlays |
| Frontend | `frontend/` | M4 | Next.js app; feature folders under `src/features` |

## Rules

- Intelligence modules are pure Python: no database, no HTTP framework. The
  backend calls them through `app.orchestration.module_registry`.
- Only `backend/app/llm` and `llm_gateway` may import a provider SDK.
- Every number shown to a creator carries its label: `potential`, `predicted`
  or `estimate`. Nothing is presented as a guaranteed outcome.
