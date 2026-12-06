import type { Metadata } from "next";
import { TopicIdeasPage } from "@/features/discover/pages/TopicIdeasPage";

export const metadata: Metadata = { title: "Topic ideas" };

export default function Page() {
  return <TopicIdeasPage />;
}
