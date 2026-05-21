import { jwtVerify } from "jose";
import { NextRequest, NextResponse } from "next/server";

const protectedPrefixes = [
  "/dashboard",
  "/subjects",
  "/practice",
  "/progress",
  "/wrong-book",
  "/favorites"
];

function jwtSecret() {
  const raw = process.env.DENKOGE_JWT_SECRET ?? "denkoge-dev-secret-change-in-production";
  return new TextEncoder().encode(raw);
}

async function sessionPayload(request: NextRequest) {
  const token = request.cookies.get("dg_session")?.value;
  if (!token) return null;
  try {
    const { payload } = await jwtVerify(token, jwtSecret(), { algorithms: ["HS256"] });
    return payload as { role?: string };
  } catch {
    return null;
  }
}

function redirectHome(request: NextRequest) {
  return NextResponse.redirect(new URL("/", request.url));
}

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (pathname.startsWith("/api/session")) {
    return NextResponse.next();
  }

  const session = await sessionPayload(request);

  if (pathname.startsWith("/admin")) {
    if (!session || session.role !== "admin") {
      return redirectHome(request);
    }
  }

  if (protectedPrefixes.some((prefix) => pathname.startsWith(prefix)) && !session) {
    return redirectHome(request);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|media).*)"]
};
