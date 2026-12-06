import type { Metadata } from "next";
import { PackagingPage } from "@/features/packaging/pages/PackagingPage";

export const metadata: Metadata = { title: "Titles and thumbnails" };

export default function Page() {
  return <PackagingPage />;
}
