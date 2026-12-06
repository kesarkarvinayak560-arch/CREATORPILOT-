"use client";

import { useEffect, useRef, useState } from "react";

const finished = (d) => d && (d.status === "done" || d.status === "failed");

/** Polls `getter(id)` until the job is done or failed. */
export function usePolling(getter, id, { intervalMs = 1500, isDone = finished } = {}) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const getterRef = useRef(getter);
  const doneRef = useRef(isDone);
  useEffect(() => {
    getterRef.current = getter;
    doneRef.current = isDone;
  });

  useEffect(() => {
    if (!id) return undefined;
    let stop = false;
    let timer;
    let failures = 0;
    const tick = async () => {
      try {
        const next = await getterRef.current(id);
        if (stop) return;
        failures = 0;
        setData(next);
        if (!doneRef.current(next)) timer = setTimeout(tick, intervalMs);
      } catch (err) {
        if (stop) return;
        failures += 1;
        if (failures <= 3) timer = setTimeout(tick, intervalMs);
        else setError(err);
      }
    };
    tick();
    return () => {
      stop = true;
      clearTimeout(timer);
    };
  }, [id, intervalMs]);

  return { data, error };
}
