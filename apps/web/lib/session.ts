import type { UserProfile } from "@denkoge/contracts";

const SESSION_KEY = "denkoge.user";

/**
 * 向后端 /api/session 发送 token，在前端域设置 httpOnly cookie，
 * 供 Next.js middleware 做页面级鉴权。
 */
function sessionEndpoint() {
  if (typeof window === "undefined") return "/api/session";
  return new URL("/api/session", window.location.origin).toString();
}

async function establishServerSession(token: string): Promise<void> {
  let res: Response;
  try {
    res = await fetch(sessionEndpoint(), {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token })
    });
  } catch (error) {
    throw new Error(error instanceof Error ? `无法建立安全会话：${error.message}` : "无法建立安全会话");
  }
  if (!res.ok) {
    throw new Error("无法建立安全会话");
  }
}

async function clearServerSession(): Promise<void> {
  try {
    await fetch(sessionEndpoint(), { method: "DELETE", credentials: "include" });
  } catch {
    /* ignore */
  }
}

export async function saveSession(user: UserProfile, token: string) {
  if (typeof window === "undefined") return;
  await establishServerSession(token);
  window.localStorage.setItem(SESSION_KEY, JSON.stringify(user));
}

export function loadSession(): UserProfile | null {
  if (typeof window === "undefined") return null;

  const raw = window.localStorage.getItem(SESSION_KEY);
  if (!raw) return null;

  try {
    return JSON.parse(raw) as UserProfile;
  } catch {
    return null;
  }
}

export async function clearSession() {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(SESSION_KEY);
  await clearServerSession();
}
