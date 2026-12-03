import { NextResponse, type NextRequest } from "next/server";

import {
  ACCESS_COOKIE,
  ACCESS_MAX_AGE,
  REFRESH_COOKIE,
  REFRESH_MAX_AGE,
  cookieOptions,
  isTokenExpired,
} from "@/lib/cookies";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

const PROTECTED_PREFIXES = ["/admin", "/mi-cuenta"];

function loginRedirect(request: NextRequest) {
  const url = request.nextUrl.clone();
  const next = `${request.nextUrl.pathname}${request.nextUrl.search}`;
  url.pathname = "/login";
  url.search = "";
  if (next && next !== "/") {
    url.searchParams.set("next", next);
  }
  const response = NextResponse.redirect(url);
  response.cookies.delete(ACCESS_COOKIE);
  response.cookies.delete(REFRESH_COOKIE);
  return response;
}

async function tryRefresh(refresh: string) {
  try {
    const response = await fetch(`${API_URL}/auth/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as { access: string; refresh?: string };
  } catch {
    return null;
  }
}

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const isProtected = PROTECTED_PREFIXES.some(
    (prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`),
  );

  if (!isProtected) {
    return NextResponse.next();
  }

  const access = request.cookies.get(ACCESS_COOKIE)?.value;
  const refresh = request.cookies.get(REFRESH_COOKIE)?.value;

  function passThrough(token: string) {
    // El render actual todavía no ve la cookie recién renovada: se la pasamos
    // a los Server Components por un header interno.
    const requestHeaders = new Headers(request.headers);
    requestHeaders.set("x-kintsugi-access", token);
    return NextResponse.next({ request: { headers: requestHeaders } });
  }

  if (access && !isTokenExpired(access)) {
    return passThrough(access);
  }

  if (!refresh) {
    return loginRedirect(request);
  }

  const tokens = await tryRefresh(refresh);
  if (!tokens) {
    return loginRedirect(request);
  }

  const response = passThrough(tokens.access);
  response.cookies.set(ACCESS_COOKIE, tokens.access, cookieOptions(ACCESS_MAX_AGE));
  if (tokens.refresh) {
    response.cookies.set(
      REFRESH_COOKIE,
      tokens.refresh,
      cookieOptions(REFRESH_MAX_AGE),
    );
  }
  return response;
}

export const config = {
  matcher: ["/admin/:path*", "/mi-cuenta/:path*"],
};
