import { Suspense } from "react";
import { DashboardLayout } from "@/app/layouts/DashboardLayout";
import { Providers } from "@/app/providers";
import { Sidebar, SidebarFallback } from "@/components/Sidebar";
import { SampleDataBanner } from "@/components/states";
import { AUTH_ENABLED } from "@/lib/config";
import { getDisplayName } from "@/lib/session";

/** Reads a cookie, so it streams in on its own instead of blocking the page. */
async function SidebarWithUser() {
  const name = await getDisplayName();
  return <Sidebar userName={name} authEnabled={AUTH_ENABLED} />;
}

/**
 * Layout for every screen after onboarding: sidebar on the left (a top bar on
 * phones), page content on the right. The "(app)" folder name is a route
 * group: it groups pages without adding "/app" to the URL.
 */
export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <DashboardLayout
      sidebar={
        <Suspense fallback={<SidebarFallback authEnabled={AUTH_ENABLED} />}>
          <SidebarWithUser />
        </Suspense>
      }
      banner={<SampleDataBanner />}
    >
      <Providers>{children}</Providers>
    </DashboardLayout>
  );
}
