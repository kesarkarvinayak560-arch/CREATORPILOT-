import { Card, Pill } from "@/components/ui";
import { compact } from "@/shared/utils/format";

/** Public stats of one channel, compared with the creator. */
export function CompetitorCard({ channel, you }) {
  const better = you && channel.views_per_subscriber > (you.views_per_subscriber ?? 0);
  return (
    <Card as="article" className="flex flex-col gap-3">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-display text-lg font-extrabold">{channel.name}</h3>
        {better && <Pill tone="highlight">beats you per subscriber</Pill>}
      </div>
      <dl className="grid grid-cols-2 gap-2 text-sm">
        <dt className="text-muted">Subscribers</dt>
        <dd className="font-semibold">{compact(channel.subscribers)}</dd>
        <dt className="text-muted">Median views</dt>
        <dd className="font-semibold">{compact(channel.median_views)}</dd>
        <dt className="text-muted">Uploads / week</dt>
        <dd className="font-semibold">{Number(channel.uploads_per_week ?? 0).toFixed(1)}</dd>
        <dt className="text-muted">Views / subscriber</dt>
        <dd className="font-semibold">{Number(channel.views_per_subscriber ?? 0).toFixed(2)}</dd>
        {channel.last_upload_days != null && (
          <>
            <dt className="text-muted">Last upload</dt>
            <dd className="font-semibold">{channel.last_upload_days} days ago</dd>
          </>
        )}
      </dl>
    </Card>
  );
}
