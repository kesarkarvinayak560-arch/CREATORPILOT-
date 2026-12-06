"use client";

import "@/styles/features.css";
import { CreatorProvider } from "@/shared/context/CreatorContext";

/** Client-side providers shared by every signed-in screen. */
export function Providers({ children }) {
  return <CreatorProvider>{children}</CreatorProvider>;
}
