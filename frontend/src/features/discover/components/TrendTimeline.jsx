import { Card, Pill, SectionTitle } from "@/components/ui";

function Sparkline({ series }) {
  if (!series?.length) return null;
  const max = Math.max(...series, 1);
  const min = Math.min(...series, 0);
  const pts = series.map((v, i) => `${(i / Math.max(series.length - 1, 1)) * 100},${30 - ((v - min) / (max - min || 1)) * 28}`);
  return (
    <svg viewBox="0 0 100 32" className="h-10 w-full" preserveAspectRatio="none" aria-hidden="true">
      <polyline points={pts.join(" ")} fill="none" stroke="currentColor" strokeWidth="2" vectorEffect="non-scaling-stroke" />
    </svg>
  );
}

/** Dated items (calendar entries or upcoming events) with an optional trend line. */
export function TrendTimeline({ title = "Timeline", items = [], series }) {
  return (
    <Card>
      <SectionTitle>{title}</SectionTitle>
      <div className="mt-2 text-marigold">
        <Sparkline series={series} />
      </div>
      <ol className="mt-3 flex flex-col gap-3 border-l border-line pl-4">
        {items.map((it, i) => (
          <li key={`${it.date}-${i}`} className="relative">
            <span className="absolute -left-[21px] top-1.5 size-2.5 rounded-full bg-marigold" />
            <div className="text-[13px] font-semibold text-muted">{it.date}</div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-semibold">{it.title ?? it.label}</span>
              {it.format && <Pill tone={it.format === "short" ? "highlight" : "neutral"}>{it.format}</Pill>}
            </div>
          </li>
        ))}
        {!items.length && <li className="text-sm text-muted">Nothing scheduled.</li>}
      </ol>
    </Card>
  );
}
