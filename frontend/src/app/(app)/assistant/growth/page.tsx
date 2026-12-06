import type { Metadata } from "next";
import { GrowthPlanPage } from "@/features/assistant/pages/GrowthPlanPage";

export const metadata: Metadata = { title: "Growth plan" };

export default function Page() {
  return <GrowthPlanPage />;
}
