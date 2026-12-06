import type { Metadata } from "next";
import { AnalyzePage } from "@/features/analyze/pages/AnalyzePage";

export const metadata: Metadata = { title: "Analyse a video" };

export default function Page() {
  return <AnalyzePage />;
}
