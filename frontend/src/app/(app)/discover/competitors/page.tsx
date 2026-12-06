import type { Metadata } from "next";
import { CompetitorInsightsPage } from "@/features/discover/pages/CompetitorInsightsPage";

export const metadata: Metadata = { title: "Competitor insights" };

export default function Page() {
  return <CompetitorInsightsPage />;
}
