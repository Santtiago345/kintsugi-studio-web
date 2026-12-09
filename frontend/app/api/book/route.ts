import { NextResponse } from "next/server";

import { ApiError, forwardBooking, getAccessToken } from "@/lib/server-api";

export async function POST(request: Request) {
  let payload: unknown;

  try {
    payload = await request.json();
  } catch {
    return NextResponse.json({ detail: "Solicitud inválida." }, { status: 400 });
  }

  if (payload === null || typeof payload !== "object" || Array.isArray(payload)) {
    return NextResponse.json({ detail: "Solicitud inválida." }, { status: 400 });
  }

  try {
    const access = await getAccessToken();
    const appointment = await forwardBooking(payload, access);
    return NextResponse.json(appointment, { status: 201 });
  } catch (error) {
    if (error instanceof ApiError) {
      return NextResponse.json(
        { detail: error.message },
        { status: error.status },
      );
    }
    return NextResponse.json(
      { detail: "No se pudo conectar con la agenda. Intenta de nuevo." },
      { status: 502 },
    );
  }
}
