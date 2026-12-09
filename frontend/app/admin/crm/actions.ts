"use server";

import { revalidatePath } from "next/cache";

import { requireStaff } from "@/lib/admin-session";
import {
  convertReferral,
  createCampaign,
  createGiftCard,
  createReferral,
  createSurvey,
  redeemGiftCard,
  rewardReferral,
} from "@/lib/server-api";

export async function createReferralAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const referrer = Number(formData.get("referrer"));
  const referredName = String(formData.get("referred_name") ?? "").trim();

  if (!Number.isInteger(referrer) || !referredName) {
    return;
  }

  await createReferral(access, {
    referrer,
    referred_name: referredName,
    referred_phone: String(formData.get("referred_phone") ?? ""),
    referred_email: String(formData.get("referred_email") ?? ""),
    notes: String(formData.get("notes") ?? ""),
  });

  revalidatePath("/admin/crm");
}

export async function convertReferralAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();
  const id = Number(formData.get("id"));
  if (!Number.isInteger(id)) {
    return;
  }
  await convertReferral(access, id);
  revalidatePath("/admin/crm");
}

export async function rewardReferralAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();
  const id = Number(formData.get("id"));
  if (!Number.isInteger(id)) {
    return;
  }
  await rewardReferral(access, id);
  revalidatePath("/admin/crm");
}

export async function createGiftCardAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const amount = Number(formData.get("initial_amount"));
  const recipientName = String(formData.get("recipient_name") ?? "").trim();
  const expiresAt = String(formData.get("expires_at") ?? "");

  if (!Number.isInteger(amount) || amount <= 0 || !recipientName) {
    return;
  }

  await createGiftCard(access, {
    initial_amount: amount,
    recipient_name: recipientName,
    purchaser_name: String(formData.get("purchaser_name") ?? ""),
    recipient_phone: String(formData.get("recipient_phone") ?? ""),
    recipient_email: String(formData.get("recipient_email") ?? ""),
    expires_at: expiresAt || null,
    notes: String(formData.get("notes") ?? ""),
  });

  revalidatePath("/admin/crm");
}

export async function redeemGiftCardAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const giftCard = Number(formData.get("gift_card"));
  const amount = Number(formData.get("amount"));

  if (!Number.isInteger(giftCard) || !Number.isInteger(amount) || amount <= 0) {
    return;
  }

  await redeemGiftCard(access, giftCard, {
    amount,
    notes: String(formData.get("notes") ?? ""),
  });

  revalidatePath("/admin/crm");
}

export async function createSurveyAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();
  const client = Number(formData.get("client"));

  if (!Number.isInteger(client)) {
    return;
  }

  await createSurvey(access, { client });
  revalidatePath("/admin/crm");
}

export async function createCampaignAction(formData: FormData): Promise<void> {
  const { access } = await requireStaff();

  const name = String(formData.get("name") ?? "").trim();
  const message = String(formData.get("message") ?? "").trim();

  if (!name || !message) {
    return;
  }

  await createCampaign(access, {
    name,
    segment: String(formData.get("segment") ?? "new"),
    channel: String(formData.get("channel") ?? "whatsapp"),
    message,
    scheduled_for: String(formData.get("scheduled_for") ?? "") || null,
    notes: String(formData.get("notes") ?? ""),
  });

  revalidatePath("/admin/crm");
}
