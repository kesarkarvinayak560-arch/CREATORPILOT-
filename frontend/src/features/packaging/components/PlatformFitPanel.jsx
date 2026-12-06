import { Card, SectionTitle } from "@/components/ui";
import { PLATFORMS } from "@/shared/constants";
import { clampScore } from "@/shared/utils/format";

/** How well the packaging fits each platform (0-100). */
export function PlatformFitPanel({ fit }) {
  if (!fit) return null;
  return (
    <Card>
      <SectionTitle>Platform fit</SectionTitle>
      <ul className="mt-4 flex flex-col gap-3">
        {PLATFORMS.filter((p) => fit[p.key] != null).map((p) => (
          <li key={p.key}>
            <div className="flex justify-between text-sm font-semibold">
              <span>{p.label}</span>
              <span>{clampScore(fit[p.key])}</span>
            </div>
            <div className="mt-1 h-2 rounded-full bg-chip">
              <div className="h-2 rounded-full bg-marigold" style={{ width: `${clampScore(fit[p.key])}%` }} />
            </div>
          </li>
        ))}
      </ul>
    </Card>
  );
}
