"use client";

import { useAsync } from "@/shared/hooks/useAsync";
import { hookVariants, packagingReport, titleVariants } from "../services/packagingApi";

/** Title variants, hooks and the packaging report for one topic. */
export function usePackaging() {
  const titles = useAsync(titleVariants);
  const hooks = useAsync(hookVariants);
  const report = useAsync(packagingReport);

  async function generate({ topic, niche, keywords = [], thumbnailText }) {
    const t = await titles.run({ topic, niche, keywords, k: 12 });
    hooks.run({ topic, niche });
    if (t?.titles?.length) {
      report.run({
        topic,
        titles: t.titles.slice(0, 6).map((x) => x.text),
        keywords,
        thumbnail_text: thumbnailText || undefined,
      });
    }
  }

  return { titles, hooks, report, generate, loading: titles.loading };
}
