"use client";

import { createContext, useContext, useEffect, useState } from "react";
import { SAMPLE } from "@/shared/constants/sampleData";
import { api } from "@/shared/services/apiClient";

const CreatorContext = createContext({ profile: null, refresh: () => {} });

/** Loads the creator profile once (`GET /api/v1/creators/me`) for every feature screen. */
export function CreatorProvider({ children }) {
  const [profile, setProfile] = useState(null);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    let cancelled = false;
    api
      .get("/creators/me", SAMPLE.profile)
      .then((p) => !cancelled && setProfile(p))
      .catch(() => !cancelled && setProfile(null));
    return () => {
      cancelled = true;
    };
  }, [version]);

  return (
    <CreatorContext.Provider value={{ profile, refresh: () => setVersion((v) => v + 1) }}>
      {children}
    </CreatorContext.Provider>
  );
}

export function useCreator() {
  return useContext(CreatorContext);
}
