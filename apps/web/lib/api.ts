import { cache } from "@/lib/cache";

function trimTrailingSlash(value: string) {
  return value.endsWith("/") ? value.slice(0, -1) : value;
}

function resolveApiBaseUrl() {
  const configured = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();

  if (typeof window === "undefined") {
    return trimTrailingSlash(configured ?? "http://localhost:8000");
  }

  const currentHost = window.location.hostname;

  try {
    if (!configured) {
      return `http://${currentHost}:8000`;
    }

    const url = new URL(configured);
    const localHosts = new Set(["localhost", "127.0.0.1", "::1"]);

    if (localHosts.has(url.hostname)) {
      return `${url.protocol}//${currentHost}:${url.port || "8000"}`;
    }

    return trimTrailingSlash(url.toString());
  } catch {
    return trimTrailingSlash(configured || "http://localhost:8000");
  }
}

function notifyApiError(message: string) {
  if (typeof window === "undefined") return;

  window.dispatchEvent(
    new CustomEvent("denkoge:api-error", {
      detail: { message }
    })
  );
}

interface ApiRequestOptions extends RequestInit {
  useCache?: boolean;
  cacheTTL?: number;
}

/**
 * 发起 API 请求。
 * 鉴权完全依赖 httpOnly cookie（credentials: "include"），不在客户端存储 token。
 */
export async function apiRequest<T>(
  path: string,
  init?: ApiRequestOptions
): Promise<T> {
  const { useCache = false, cacheTTL, ...fetchInit } = init || {};

  // 只对GET请求使用缓存
  const cacheKey = `api:${path}`;
  if (useCache && (!fetchInit.method || fetchInit.method === "GET")) {
    const cached = cache.get<T>(cacheKey);
    if (cached) {
      return cached;
    }
  }

  let response: Response;

  const mergedHeaders = new Headers(fetchInit?.headers ?? undefined);
  if (!mergedHeaders.has("Content-Type")) {
    mergedHeaders.set("Content-Type", "application/json");
  }

  try {
    response = await fetch(`${resolveApiBaseUrl()}${path}`, {
      ...fetchInit,
      headers: mergedHeaders,
      credentials: "include",
      cache: "no-store"
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "网络请求失败";
    notifyApiError(message);
    throw new Error(message);
  }

  if (!response.ok) {
    const text = await response.text();
    let message = text || `Request failed: ${response.status}`;

    try {
      const payload = JSON.parse(text) as { detail?: unknown; message?: unknown };
      const detail = payload.detail ?? payload.message;
      if (typeof detail === "string") {
        message = detail;
      } else if (Array.isArray(detail) && detail.length > 0) {
        message = detail
          .map((item) => {
            if (typeof item === "string") return item;
            if (item && typeof item === "object" && "msg" in item) {
              return String((item as { msg: unknown }).msg);
            }
            return null;
          })
          .filter(Boolean)
          .join("；") || message;
      }
    } catch {
      // Keep the raw response text when the server does not return JSON.
    }

    if (response.status === 401 && message === "未登录") {
      if (typeof window !== "undefined") {
        window.localStorage.removeItem("denkoge.user");
        window.location.href = "/";
      }
      throw new Error(message);
    }

    notifyApiError(message);
    throw new Error(message);
  }

  const data = await response.json() as T;

  // 缓存成功的GET请求结果
  if (useCache && (!fetchInit.method || fetchInit.method === "GET")) {
    cache.set(cacheKey, data, cacheTTL);
  }

  return data;
}

export { resolveApiBaseUrl };
