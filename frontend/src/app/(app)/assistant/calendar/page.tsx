import type { Metadata } from "next";
import { ContentCalendarPage } from "@/features/assistant/pages/ContentCalendarPage";

export const metadata: Metadata = { title: "Content calendar" };

export default function Page() {
  return <ContentCalendarPage />;
}
