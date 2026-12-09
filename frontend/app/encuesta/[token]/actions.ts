"use server";

import { redirect } from "next/navigation";

import { submitPublicSurvey } from "@/lib/server-api";

export async function submitSurveyAction(formData: FormData): Promise<void> {
  const token = String(formData.get("token") ?? "");
  const rating = Number(formData.get("rating"));
  const comment = String(formData.get("comment") ?? "");

  if (!token || !Number.isInteger(rating) || rating < 1 || rating > 5) {
    return;
  }

  try {
    await submitPublicSurvey(token, { rating, comment });
  } catch {
    redirect(`/encuesta/${token}?error=1`);
  }

  redirect(`/encuesta/${token}?sent=1`);
}
