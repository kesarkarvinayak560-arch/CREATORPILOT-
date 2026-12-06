import type { Metadata } from "next";
import { ScriptAnalysisPage } from "@/features/analyze/pages/ScriptAnalysisPage";

export const metadata: Metadata = { title: "Script check" };

export default function Page() {
  return <ScriptAnalysisPage />;
}
