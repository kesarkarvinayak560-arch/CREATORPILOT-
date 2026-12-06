/**
 * Signed-in screens: sidebar on the left (top bar on phones), content on the right.
 * Used by src/app/(app)/layout.tsx, which passes the sidebar it renders on the server.
 */
export function DashboardLayout({ sidebar, banner, children }) {
  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      {sidebar}
      <main className="min-w-0 flex-1 px-4 pb-16 pt-5 sm:px-8 md:pt-8 xl:px-12">
        <div className="mx-auto max-w-[1440px]">
          {banner}
          {children}
        </div>
      </main>
    </div>
  );
}
