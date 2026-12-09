"use server";

import { revalidatePath } from "next/cache";

import { requireStaff } from "@/lib/admin-session";
import {
  createPayable,
  createSupplier,
  createSupplierPayment,
} from "@/lib/server-api";

export async function createSupplierAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const name = String(formData.get("name") ?? "").trim();
  if (!name) {
    return;
  }

  await createSupplier(access, {
    name,
    document: String(formData.get("document") ?? ""),
    contact_name: String(formData.get("contact_name") ?? ""),
    phone: String(formData.get("phone") ?? ""),
    email: String(formData.get("email") ?? ""),
    address: String(formData.get("address") ?? ""),
    notes: String(formData.get("notes") ?? ""),
  });

  revalidatePath("/admin/proveedores");
}

export async function createPayableAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const supplier = Number(formData.get("supplier"));
  const amount = Number(formData.get("amount"));
  const concept = String(formData.get("concept") ?? "").trim();
  const issueDate = String(formData.get("issue_date") ?? "");
  const dueDate = String(formData.get("due_date") ?? "");

  if (!Number.isInteger(supplier) || !Number.isInteger(amount) || amount <= 0) {
    return;
  }
  if (!concept || !issueDate || !dueDate) {
    return;
  }

  await createPayable(access, {
    supplier,
    concept,
    invoice_number: String(formData.get("invoice_number") ?? ""),
    amount,
    issue_date: issueDate,
    due_date: dueDate,
    notes: String(formData.get("notes") ?? ""),
  });

  revalidatePath("/admin/proveedores");
  revalidatePath("/admin/caja");
}

export async function registerSupplierPaymentAction(
  formData: FormData,
): Promise<void> {
  const { access } = await requireStaff();

  const payable = Number(formData.get("payable"));
  const amount = Number(formData.get("amount"));
  const method = String(formData.get("method") ?? "transfer");
  const reference = String(formData.get("reference") ?? "");
  const notes = String(formData.get("notes") ?? "");

  if (!Number.isInteger(payable) || !Number.isInteger(amount) || amount <= 0) {
    return;
  }

  await createSupplierPayment(access, {
    payable,
    amount,
    method,
    reference,
    notes,
  });

  revalidatePath("/admin/proveedores");
  revalidatePath("/admin/caja");
  revalidatePath("/admin/gastos");
}
