import type { Metadata } from "next";
import { AudienceInsightsPage } from "@/features/analyze/pages/AudienceInsightsPage";

export const metadata: Metadata = { title: "Audience insights" };

export default function Page() {
  return <AudienceInsightsPage />;
}
