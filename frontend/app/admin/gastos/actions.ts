"use server";

import { revalidatePath } from "next/cache";

import { requireStaff } from "@/lib/admin-session";
import { createExpense } from "@/lib/server-api";

export async function registerExpenseAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const amount = Number(formData.get("amount"));
  const category = String(formData.get("category") ?? "supplies");
  const description = String(formData.get("description") ?? "").trim();
  const paymentMethod = String(formData.get("payment_method") ?? "cash");
  const occurredOn = String(formData.get("occurred_on") ?? "");
  const notes = String(formData.get("notes") ?? "");

  if (!Number.isInteger(amount) || amount <= 0 || !description || !occurredOn) {
    return;
  }

  await createExpense(access, {
    amount,
    category,
    description,
    payment_method: paymentMethod,
    occurred_on: occurredOn,
    notes,
  });

  revalidatePath("/admin/gastos");
  revalidatePath("/admin/caja");
  revalidatePath("/admin");
}
