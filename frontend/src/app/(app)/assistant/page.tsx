import type { Metadata } from "next";
import { AssistantPage } from "@/features/assistant/pages/AssistantPage";

export const metadata: Metadata = { title: "Creator Assistant" };

export default function Page() {
  return <AssistantPage />;
}
