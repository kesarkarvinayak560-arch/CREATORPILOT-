import { SubNav } from "@/shared/components/SubNav";
import { FEATURE_ROUTES as R } from "@/shared/constants";

export function AnalyzeNav() {
  return (
    <SubNav
      items={[
        { href: R.analyze, label: "Video review" },
        { href: R.scriptCheck, label: "Script check" },
        { href: R.retention, label: "Drop-off map" },
        { href: R.audience, label: "Audience" },
      ]}
    />
  );
}
