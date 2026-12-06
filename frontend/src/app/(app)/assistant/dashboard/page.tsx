import type { Metadata } from "next";
import { CreatorDashboardPage } from "@/features/assistant/pages/CreatorDashboardPage";

export const metadata: Metadata = { title: "Dashboard" };

export default function Page() {
  return <CreatorDashboardPage />;
}
