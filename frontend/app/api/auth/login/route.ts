import { NextResponse } from "next/server";

import { isStaffRole } from "@/lib/auth";
import {
  ACCESS_COOKIE,
  ACCESS_MAX_AGE,
  REFRESH_COOKIE,
  REFRESH_MAX_AGE,
  cookieOptions,
  getMe,
  loginRequest,
} from "@/lib/server-api";

interface LoginBody {
  username?: unknown;
  password?: unknown;
}

export async function POST(request: Request) {
  let body: LoginBody;

  try {
    body = (await request.json()) as LoginBody;
  } catch {
    return NextResponse.json({ detail: "Solicitud inválida." }, { status: 400 });
  }

  const username = typeof body.username === "string" ? body.username.trim() : "";
  const password = typeof body.password === "string" ? body.password : "";

  if (!username || !password) {
    return NextResponse.json(
      { detail: "Usuario y contraseña son obligatorios." },
      { status: 400 },
    );
  }

  try {
    const tokens = await loginRequest(username, password);
    const user = await getMe(tokens.access);

    const response = NextResponse.json({
      user,
      redirect: isStaffRole(user.role) ? "/admin" : "/mi-cuenta",
    });

    response.cookies.set(ACCESS_COOKIE, tokens.access, cookieOptions(ACCESS_MAX_AGE));
    response.cookies.set(
      REFRESH_COOKIE,
      tokens.refresh,
      cookieOptions(REFRESH_MAX_AGE),
    );

    return response;
  } catch {
    return NextResponse.json(
      { detail: "Usuario o contraseña incorrectos." },
      { status: 401 },
    );
  }
}
