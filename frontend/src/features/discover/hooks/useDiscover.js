"use client";

import { useAsync } from "@/shared/hooks/useAsync";
import { getCalendar, getRpm, getToday } from "../services/discoverApi";

/** Today's brief (ideas, news, RPM) plus the suggested calendar. */
export function useDiscover() {
  const today = useAsync(getToday, { immediate: true, args: [] });
  const calendar = useAsync(getCalendar, { immediate: true, args: [2, 2] });
  const rpm = useAsync(getRpm, { immediate: true, args: [] });
  return { today, calendar, rpm };
}
