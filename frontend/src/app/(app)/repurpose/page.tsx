import type { Metadata } from "next";
import { RepurposePage } from "@/features/repurpose/pages/RepurposePage";

export const metadata: Metadata = { title: "Repurpose" };

export default function Page() {
  return <RepurposePage />;
}
