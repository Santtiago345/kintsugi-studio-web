"use server";

import { revalidatePath } from "next/cache";

import { requireStaff } from "@/lib/admin-session";
import {
  createCommissionAdjustment,
  createSettlement,
  paySettlement,
} from "@/lib/server-api";

export async function registerAdjustmentAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const professional = Number(formData.get("professional"));
  const amount = Number(formData.get("amount"));
  const kind = String(formData.get("kind") ?? "advance");
  const date = String(formData.get("date") ?? "");
  const concept = String(formData.get("concept") ?? "").trim();
  const notes = String(formData.get("notes") ?? "");

  if (!Number.isInteger(professional) || !Number.isInteger(amount) || amount <= 0) {
    return;
  }
  if (!date || !concept) {
    return;
  }

  await createCommissionAdjustment(access, {
    professional,
    date,
    kind,
    amount,
    concept,
    notes,
  });

  revalidatePath("/admin/comisiones");
}

export async function settleWeekAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const professional = Number(formData.get("professional"));
  const weekStart = String(formData.get("week_start") ?? "");

  if (!Number.isInteger(professional) || !weekStart) {
    return;
  }

  await createSettlement(access, {
    professional,
    week_start: weekStart,
  });

  revalidatePath("/admin/comisiones");
}

export async function paySettlementAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const settlement = Number(formData.get("settlement"));

  if (!Number.isInteger(settlement)) {
    return;
  }

  await paySettlement(access, settlement);

  revalidatePath("/admin/comisiones");
}
