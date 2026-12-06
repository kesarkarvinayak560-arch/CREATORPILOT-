import { Card, Pill, SectionTitle } from "@/components/ui";

function hourLabel(h) {
  if (h == null) return "";
  const n = Number(h);
  return `${n % 12 || 12} ${n < 12 ? "am" : "pm"}`;
}

/** Best day and hour to publish, and what it is based on. */
export function PostingTimeCard({ data }) {
  if (!data) return null;
  return (
    <Card>
      <SectionTitle>Best time to post</SectionTitle>
      <div className="mt-2 font-display text-3xl font-extrabold">
        {data.day} {hourLabel(data.hour)}
      </div>
      {data.basis && <p className="mt-1 text-sm text-muted">Based on {data.basis}.</p>}
      {data.alternatives?.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-2">
          {data.alternatives.map((a, i) => (
            <Pill key={i}>
              {a.day} {hourLabel(a.hour)}
            </Pill>
          ))}
        </div>
      )}
    </Card>
  );
}
