import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  experimental: {
    // src/proxy.ts matches /api/clips, so Next buffers upload bodies there.
    // The default 10MB cap truncated video uploads; match the backend's 500MB limit.
    proxyClientMaxBodySize: "500mb",
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
