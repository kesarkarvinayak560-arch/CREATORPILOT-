import { Card, Pill, SectionTitle } from "@/components/ui";
import { ScoreRing } from "@/shared/components/ScoreRing";
import { scoreTone } from "@/shared/utils/format";

/** "Potential" score out of 100, always with its breakdown. */
export function VideoScoreCard({ result }) {
  if (!result || result.overall_score == null) return null;
  return (
    <Card className="flex flex-col gap-5 md:flex-row md:items-start">
      <ScoreRing score={result.overall_score} label={result.score_label ?? "potential"} />
      <div className="flex-1">
        <SectionTitle>Why this score</SectionTitle>
        <p className="mt-1 text-sm text-muted">
          Potential, not a prediction: it shows how well the video follows patterns that tend to perform.
        </p>
        <ul className="mt-4 flex flex-col gap-3">
          {(result.breakdown ?? []).map((part) => (
            <li key={part.key} className="flex items-start justify-between gap-4">
              <div>
                <div className="font-semibold">{part.label}</div>
                {part.note && <div className="text-sm text-muted">{part.note}</div>}
              </div>
              <Pill tone={scoreTone(part.score)}>{part.score}</Pill>
            </li>
          ))}
        </ul>
      </div>
    </Card>
  );
}
