import type { Metadata } from "next";
import { Suspense } from "react";
import { Skeleton } from "@/components/states";
import { VideoReportPage } from "@/features/analyze/pages/VideoReportPage";

export const metadata: Metadata = { title: "Video report" };

export default function Page() {
  return (
    <Suspense fallback={<Skeleton className="h-64" />}>
      <VideoReportPage />
    </Suspense>
  );
}
