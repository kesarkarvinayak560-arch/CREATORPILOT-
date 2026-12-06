/**
 * Browser-side client for the /api/v1 endpoints added for the CIOS features.
 *
 * Mirrors src/lib/api.ts: same base URL, same problem+json error handling,
 * and in sample-data mode (NEXT_PUBLIC_USE_MOCKS=true) each call resolves
 * with the sample value passed by the feature service instead of hitting
 * the network. Browser calls carry no token (see API_CONTRACT.md, "Auth").
 */
import { ApiError } from "@/lib/api";
import { apiUrl, USE_MOCKS } from "@/lib/config";

const V1 = "/api/v1";

export const SAMPLE_MODE = USE_MOCKS;

/** Absolute URL of an /api/v1 path, for links and downloads. */
export function apiHref(path) {
  return `${apiUrl()}${V1}${path}`;
}

async function send(path, init = {}) {
  const isForm = typeof FormData !== "undefined" && init.body instanceof FormData;
  let res;
  try {
    res = await fetch(apiHref(path), {
      ...init,
      headers: {
        Accept: "application/json",
        ...(init.body && !isForm ? { "Content-Type": "application/json" } : {}),
        ...init.headers,
      },
    });
  } catch {
    throw new ApiError("Can't reach the CreatorPilot server. Check that the backend is running.", 0, "network");
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status}).`;
    let code = "http_error";
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
      else if (body.title) detail = body.title;
      code = body.code ?? code;
    } catch {
      // not JSON: keep the generic message
    }
    throw new ApiError(detail, res.status, code);
  }
  if (res.status === 204) return undefined;
  return res.json();
}

function sample(value) {
  const data = typeof value === "function" ? value() : structuredClone(value);
  return new Promise((resolve) => setTimeout(() => resolve(data), 300));
}

function call(path, init, fallback) {
  if (SAMPLE_MODE && fallback !== undefined) return sample(fallback);
  return send(path, init);
}

const json = (body) => (body === undefined ? undefined : JSON.stringify(body));

export const api = {
  get: (path, fallback) => call(path, {}, fallback),
  post: (path, body, fallback) => call(path, { method: "POST", body: json(body) }, fallback),
  put: (path, body, fallback) => call(path, { method: "PUT", body: json(body) }, fallback),
  patch: (path, body, fallback) => call(path, { method: "PATCH", body: json(body) }, fallback),
  del: (path, fallback = null) => call(path, { method: "DELETE" }, fallback),
  form: (path, formData, fallback) => call(path, { method: "POST", body: formData }, fallback),
};

/** `?a=1&b=2` from an object, skipping empty values. */
export function query(params) {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") q.set(k, String(v));
  });
  const s = q.toString();
  return s ? `?${s}` : "";
}
