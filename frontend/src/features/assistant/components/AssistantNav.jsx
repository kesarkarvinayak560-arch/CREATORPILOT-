import { SubNav } from "@/shared/components/SubNav";
import { FEATURE_ROUTES as R } from "@/shared/constants";

export function AssistantNav() {
  return (
    <SubNav
      items={[
        { href: R.assistant, label: "Chat" },
        { href: R.dashboard, label: "Dashboard" },
        { href: R.calendar, label: "Calendar" },
        { href: R.growth, label: "Growth plan" },
      ]}
    />
  );
}
