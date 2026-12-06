# Frontend navigation

The app is Next.js (App Router). Screens live in `src/app/(app)/<route>/page.tsx`
and render a page component from `src/features/<area>/pages`.

| Sidebar | Route | Page component | Backend |
|---|---|---|---|
| Today | `/today`, `/ideas/[id]` | existing screens | `/today`, `/ideas/{id}`, `/ideas/{id}/kit` |
| Review a draft | `/review` | existing `ReviewTool` | `/analysis` |
| Thumbnails | `/thumbnails` | existing `ThumbnailTool` | `/thumbnails/check` |
| Clips | `/clips` | existing `ClipsTool` | `/repurposing` |
| Discover | `/discover` | `DiscoverPage` | `/today`, `/discovery/calendar`, `/niche/rpm` |
| | `/discover/topics` | `TopicIdeasPage` | `/today` |
| | `/discover/competitors` | `CompetitorInsightsPage` | `/competitors/analyze` |
| | `/discover/niche` | `NicheDashboardPage` | `/niche/digest/{kind}`, `/niche/rpm`, `/niche/sources` |
| Analyze | `/analyze` | `AnalyzePage` | `/analysis` |
| | `/analyze/report?job=` | `VideoReportPage` | `/analysis/{id}`, `/recommendations/from-analysis/{id}`, `/outcomes/{video_id}` |
| | `/analyze/script` | `ScriptAnalysisPage` | `/analysis/script-check` |
| | `/analyze/retention` | `RetentionPage` | `/retention/script`, `/retention/{job_id}` |
| | `/analyze/audience` | `AudienceInsightsPage` | `/audience/analyze` |
| Packaging | `/packaging` | `PackagingPage` | `/packaging/titles`, `/packaging/hooks`, `/packaging/report`, `/thumbnails/check`, `/experiments` |
| Repurpose | `/repurpose` | `RepurposePage` | `/api/clips/*` (Next.js proxy to `/repurposing`, clip preview/download), `/clip-projects/*`, `/exports`, `/publish/*` |
| Assistant | `/assistant` | `AssistantPage` | `/assistant/ask`, `/assistant/conversations` |
| | `/assistant/dashboard` | `CreatorDashboardPage` | `/today`, `/recommendations`, `/growth-plan/*`, `/niche/digest/weekly`, `/analytics/overview` |
| | `/assistant/calendar` | `ContentCalendarPage` | `/discovery/calendar`, `/ideas/{id}/kit` |
| | `/assistant/growth` | `GrowthPlanPage` | `/growth-plan` |

## Structure

```
src/
  app/            routes, providers.jsx, layouts/ (DashboardLayout, AuthLayout)
  features/       analyze, packaging, discover, repurpose, assistant
                  each: pages/ components/ services/ hooks/
  shared/         components, services (apiClient), hooks, context, utils, constants
  styles/         feature CSS not covered by Tailwind utilities
  assets/         bundled images
```

The CIOS layout lists `App.jsx`, `router.jsx`, `main.jsx` and `vite.config.js`
from a Vite setup. The project kept Next.js, where the file-system router and
`layout.tsx` files replace them, so those four files are intentionally absent.

## Sample data

With `NEXT_PUBLIC_USE_MOCKS=true` every feature service returns data from
`src/shared/constants/sampleData.js` (or `src/mocks`), so all screens render
without a backend.
