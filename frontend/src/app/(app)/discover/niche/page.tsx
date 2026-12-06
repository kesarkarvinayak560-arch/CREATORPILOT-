import type { Metadata } from "next";
import { NicheDashboardPage } from "@/features/discover/pages/NicheDashboardPage";

export const metadata: Metadata = { title: "Niche dashboard" };

export default function Page() {
  return <NicheDashboardPage />;
}
