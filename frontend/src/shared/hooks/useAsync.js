"use client";

import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Runs an async function and tracks `{ data, error, loading }`.
 * `immediate: true` runs it once on mount with `args`.
 */
export function useAsync(fn, { immediate = false, args = [] } = {}) {
  const [state, setState] = useState({ data: null, error: null, loading: immediate });
  const alive = useRef(true);
  const fnRef = useRef(fn);

  useEffect(() => {
    fnRef.current = fn;
  });

  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
    };
  }, []);

  const run = useCallback(async (...callArgs) => {
    setState((s) => ({ ...s, loading: true, error: null }));
    try {
      const data = await fnRef.current(...callArgs);
      if (alive.current) setState({ data, error: null, loading: false });
      return data;
    } catch (error) {
      if (alive.current) setState((s) => ({ ...s, error, loading: false }));
      return undefined;
    }
  }, []);

  const argsKey = JSON.stringify(args);
  useEffect(() => {
    if (immediate) run(...JSON.parse(argsKey));
  }, [immediate, argsKey, run]);

  const setData = useCallback((data) => setState((s) => ({ ...s, data })), []);
  return { ...state, run, setData };
}
