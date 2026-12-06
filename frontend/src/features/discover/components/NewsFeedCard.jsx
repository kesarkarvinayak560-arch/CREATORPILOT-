import { Card, Pill } from "@/components/ui";

function ago(iso) {
  const ms = Date.now() - new Date(iso).getTime();
  if (!Number.isFinite(ms)) return "";
  const h = Math.round(ms / 3_600_000);
  return h < 24 ? `${Math.max(h, 0)}h ago` : `${Math.round(h / 24)}d ago`;
}

/** One news / blog / trend item from the creator's niche feeds, with a source link. */
export function NewsFeedCard({ item }) {
  return (
    <Card as="article" className="flex flex-col gap-2 p-5">
      <div className="flex flex-wrap items-center gap-2 text-[13px] text-muted">
        <Pill tone={item.kind === "trend" ? "highlight" : "neutral"}>{item.kind}</Pill>
        <span>{item.source}</span>
        {item.published_at && <span>{ago(item.published_at)}</span>}
      </div>
      <a href={item.url} target="_blank" rel="noopener noreferrer" className="font-semibold hover:underline">
        {item.title}
      </a>
      {item.angle && <p className="text-sm text-muted">Video angle: {item.angle}</p>}
    </Card>
  );
}
