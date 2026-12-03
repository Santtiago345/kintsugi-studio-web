"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import {
  ApiError,
  cancelAppointment,
  currentUser,
  getAccessToken,
  rescheduleAppointment,
} from "@/lib/server-api";

export interface AppointmentActionState {
  error?: string;
  ok?: boolean;
}

async function requireSession() {
  const user = await currentUser();
  if (!user) {
    redirect("/login?next=/mi-cuenta");
  }

  const access = await getAccessToken();
  if (!access) {
    redirect("/login?next=/mi-cuenta");
  }

  return { user, access };
}

export async function cancelAppointmentAction(
  _previous: AppointmentActionState,
  formData: FormData,
): Promise<AppointmentActionState> {
  const { access } = await requireSession();
  const id = Number(formData.get("id"));

  if (!Number.isInteger(id) || id <= 0) {
    return { error: "La cita no es válida." };
  }

  try {
    await cancelAppointment(access, id);
    revalidatePath("/mi-cuenta");
    return { ok: true };
  } catch (error) {
    if (error instanceof ApiError) {
      return { error: "No se pudo cancelar. Puede que ya no esté disponible." };
    }
    return { error: "No se pudo cancelar la cita." };
  }
}

export async function rescheduleAppointmentAction(
  _previous: AppointmentActionState,
  formData: FormData,
): Promise<AppointmentActionState> {
  const { access } = await requireSession();
  const id = Number(formData.get("id"));
  const date = String(formData.get("date") ?? "");
  const startTime = String(formData.get("start_time") ?? "");

  if (!Number.isInteger(id) || id <= 0) {
    return { error: "La cita no es válida." };
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^\d{2}:\d{2}/.test(startTime)) {
    return { error: "Elige una fecha y una hora válidas." };
  }

  try {
    await rescheduleAppointment(access, id, date, startTime);
    revalidatePath("/mi-cuenta");
    return { ok: true };
  } catch (error) {
    if (error instanceof ApiError) {
      if (error.status === 409) {
        return { error: "Ese horario acaba de ocuparse. Elige otro." };
      }
      if (error.status === 400) {
        return { error: "La nueva hora no está disponible para este servicio." };
      }
      return { error: "No se pudo reprogramar la cita." };
    }
    return { error: "No se pudo reprogramar la cita." };
  }
}
