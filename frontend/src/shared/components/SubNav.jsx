"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

/** Tabs that link between the pages of one feature. */
export function SubNav({ items }) {
  const pathname = usePathname();
  return (
    <nav aria-label="Section" className="flex flex-wrap gap-2">
      {items.map(({ href, label }) => {
        const active = pathname === href;
        return (
          <Link
            key={href}
            href={href}
            aria-current={active ? "page" : undefined}
            className={`rounded-xl px-3.5 py-2 text-sm font-semibold transition-colors ${
              active ? "bg-marigold-soft text-marigold-ink" : "text-muted hover:bg-chip hover:text-ink"
            }`}
          >
            {label}
          </Link>
        );
      })}
    </nav>
  );
}
