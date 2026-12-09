"use server";

import { revalidatePath } from "next/cache";

import { requireStaff } from "@/lib/admin-session";
import { createCashClosing, createPayment } from "@/lib/server-api";

export async function registerPaymentAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const amount = Number(formData.get("amount"));
  const method = String(formData.get("method") ?? "cash");
  const appointmentRaw = String(formData.get("appointment") ?? "");
  const notes = String(formData.get("notes") ?? "");
  const markCompleted = formData.get("mark_completed") === "on";

  if (!Number.isInteger(amount) || amount <= 0) {
    return;
  }

  const appointment = appointmentRaw ? Number(appointmentRaw) : null;

  await createPayment(access, {
    amount,
    method,
    appointment: Number.isInteger(appointment) ? appointment : null,
    notes,
    mark_completed: markCompleted,
  });

  revalidatePath("/admin/caja");
  revalidatePath("/admin");
  revalidatePath("/admin/agenda");
}

export async function closeCashAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const date = String(formData.get("date") ?? "");
  const countedCash = Number(formData.get("counted_cash"));
  const notes = String(formData.get("notes") ?? "");

  if (!date || !Number.isInteger(countedCash) || countedCash < 0) {
    return;
  }

  await createCashClosing(access, {
    date,
    counted_cash: countedCash,
    notes,
  });

  revalidatePath("/admin/caja");
  revalidatePath("/admin");
}
