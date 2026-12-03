export const ACCESS_COOKIE = "kintsugi_access";
export const REFRESH_COOKIE = "kintsugi_refresh";

export const ACCESS_MAX_AGE = 60 * 60;
export const REFRESH_MAX_AGE = 60 * 60 * 24 * 7;

export function cookieOptions(maxAge: number) {
  return {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    path: "/",
    maxAge,
  };
}

/** Decodifica el payload de un JWT sin validar la firma (solo para leer `exp`). */
export function isTokenExpired(token: string, skewSeconds = 15): boolean {
  try {
    const [, payload] = token.split(".");
    if (!payload) {
      return true;
    }
    const normalized = payload.replace(/-/g, "+").replace(/_/g, "/");
    const decoded = JSON.parse(atob(normalized)) as { exp?: number };
    if (typeof decoded.exp !== "number") {
      return true;
    }
    return decoded.exp * 1000 <= Date.now() + skewSeconds * 1000;
  } catch {
    return true;
  }
}
