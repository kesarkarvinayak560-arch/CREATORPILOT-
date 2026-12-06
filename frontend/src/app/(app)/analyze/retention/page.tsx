import type { Metadata } from "next";
import { RetentionPage } from "@/features/analyze/pages/RetentionPage";

export const metadata: Metadata = { title: "Drop-off map" };

export default function Page() {
  return <RetentionPage />;
}
