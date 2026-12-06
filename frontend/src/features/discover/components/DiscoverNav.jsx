import { SubNav } from "@/shared/components/SubNav";
import { FEATURE_ROUTES as R } from "@/shared/constants";

export function DiscoverNav() {
  return (
    <SubNav
      items={[
        { href: R.discover, label: "Overview" },
        { href: R.topics, label: "Topic ideas" },
        { href: R.competitors, label: "Competitors" },
        { href: R.niche, label: "Niche dashboard" },
      ]}
    />
  );
}
