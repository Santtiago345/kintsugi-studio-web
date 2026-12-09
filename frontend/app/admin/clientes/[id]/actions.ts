"use server";

import { revalidatePath } from "next/cache";

import { requireStaff } from "@/lib/admin-session";
import { updateClient } from "@/lib/server-api";

export async function updateClientAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const id = Number(formData.get("id"));
  if (!Number.isInteger(id) || id <= 0) {
    return;
  }

  const name = String(formData.get("name") ?? "").trim();
  const phone = String(formData.get("phone") ?? "").trim();
  const email = String(formData.get("email") ?? "").trim();
  const document = String(formData.get("document") ?? "").trim();
  const birthday = String(formData.get("birthday") ?? "").trim();
  const notes = String(formData.get("notes") ?? "");
  const isActive = formData.get("is_active") === "on";

  const payload: {
    name?: string;
    phone: string;
    email: string;
    document: string;
    birthday: string | null;
    notes: string;
    is_active: boolean;
  } = {
    phone,
    email,
    document,
    birthday: birthday || null,
    notes,
    is_active: isActive,
  };

  if (name) {
    payload.name = name;
  }

  await updateClient(access, id, payload);

  revalidatePath(`/admin/clientes/${id}`);
  revalidatePath("/admin/clientes");
}
