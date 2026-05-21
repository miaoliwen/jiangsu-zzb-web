import { jwtVerify } from "jose";
import { NextRequest, NextResponse } from "next/server";

function jwtSecret() {
  const raw = process.env.DENKOGE_JWT_SECRET ?? "denkoge-dev-secret-change-in-production";
  return new TextEncoder().encode(raw);
}

function cookieSecure(request: NextRequest) {
  const configured = process.env.DENKOGE_COOKIE_SECURE?.trim().toLowerCase();
  if (configured === "true") return true;
  if (configured === "false") return false;
  return request.nextUrl.protocol === "https:";
}

export async function POST(request: NextRequest) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ detail: "无效请求体" }, { status: 400 });
  }
  const token =
    typeof body === "object" && body !== null && "token" in body && typeof (body as { token: unknown }).token === "string"
      ? (body as { token: string }).token
      : "";
  if (!token) {
    return NextResponse.json({ detail: "缺少 token" }, { status: 400 });
  }
  try {
    await jwtVerify(token, jwtSecret(), { algorithms: ["HS256"] });
  } catch {
    return NextResponse.json({ detail: "无效 token" }, { status: 401 });
  }
  const res = NextResponse.json({ ok: true });
  res.cookies.set("dg_session", token, {
    httpOnly: true,
    sameSite: "lax",
    secure: cookieSecure(request),
    path: "/",
    maxAge: 60 * 60 * 24 * 7
  });
  return res;
}

export async function DELETE() {
  const res = NextResponse.json({ ok: true });
  res.cookies.set("dg_session", "", {
    httpOnly: true,
    path: "/",
    maxAge: 0
  });
  return res;
}
