import { CopyButton } from "@/components/CopyButton";
import { Card, Pill, SectionTitle } from "@/components/ui";
import { TagList } from "@/shared/components/TagList";

/** One-click kit: titles with scores, thumbnail concepts, description, hashtags, hook, outline, time. */
export function ContentKitCard({ kit }) {
  if (!kit) return null;
  return (
    <Card className="flex flex-col gap-4">
      <SectionTitle>Content kit</SectionTitle>
      <ul className="flex flex-col gap-2">
        {kit.titles?.map((t) => (
          <li key={t.text} className="flex items-center gap-3">
            <span className="flex-1 font-semibold">{t.text}</span>
            <Pill>{t.score}</Pill>
            <CopyButton text={t.text} />
          </li>
        ))}
      </ul>
      {kit.hook && (
        <p>
          <span className="font-semibold">Hook: </span>
          {kit.hook}
        </p>
      )}
      {kit.outline?.length > 0 && (
        <ol className="list-decimal pl-5 text-sm">
          {kit.outline.map((o) => (
            <li key={o}>{o}</li>
          ))}
        </ol>
      )}
      {kit.thumbnail_concepts?.length > 0 && (
        <div>
          <div className="text-sm font-semibold">Thumbnail concepts</div>
          <ul className="list-disc pl-5 text-sm">
            {kit.thumbnail_concepts.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
        </div>
      )}
      {kit.description && <p className="whitespace-pre-wrap text-sm text-muted">{kit.description}</p>}
      <TagList items={kit.hashtags} empty="" />
      {kit.best_time && <Pill tone="highlight">Post: {kit.best_time}</Pill>}
    </Card>
  );
}
