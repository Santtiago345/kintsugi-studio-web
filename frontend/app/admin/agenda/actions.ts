"use server";

import { revalidatePath } from "next/cache";

import { getAccessToken, updateAppointmentStatus } from "@/lib/server-api";

const ALLOWED = new Set(["pending", "confirmed", "completed", "cancelled", "no_show"]);

export async function setAppointmentStatus(formData: FormData): Promise<void> {
  const access = await getAccessToken();
  if (!access) {
    return;
  }

  const id = Number(formData.get("id"));
  const status = String(formData.get("status") ?? "");

  if (!Number.isInteger(id) || id <= 0 || !ALLOWED.has(status)) {
    return;
  }

  await updateAppointmentStatus(access, id, status);
  revalidatePath("/admin/agenda");
  revalidatePath("/admin");
}
