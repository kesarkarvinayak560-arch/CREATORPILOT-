import { CopyButton } from "@/components/CopyButton";
import { Card, Pill, SectionTitle } from "@/components/ui";

/** Opening lines for the first 5 seconds, previewed on a phone frame. */
export function HookPreview({ data }) {
  if (!data?.hooks?.length) return null;
  const [first, ...rest] = data.hooks;
  return (
    <Card className="flex flex-col gap-5 sm:flex-row">
      <div className="cp-phone flex items-center justify-center p-5 text-center text-lg font-extrabold">{first.text}</div>
      <div className="flex-1">
        <SectionTitle>Hook lines</SectionTitle>
        <ul className="mt-3 flex flex-col gap-3">
          {data.hooks.map((h) => (
            <li key={h.text} className="flex items-start gap-3">
              <Pill>{h.style}</Pill>
              <span className="flex-1">{h.text}</span>
              <CopyButton text={h.text} />
            </li>
          ))}
        </ul>
        {rest.length === 0 && <p className="mt-2 text-sm text-muted">Only one hook generated.</p>}
      </div>
    </Card>
  );
}
