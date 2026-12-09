import type { Metadata } from "next";
import { notFound } from "next/navigation";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";
import { getPublicSurvey } from "@/lib/server-api";

import { submitSurveyAction } from "./actions";

export const metadata: Metadata = {
  title: "Encuesta de satisfacción",
  description: "Cuéntanos cómo fue tu experiencia en Kintsugi Studio.",
};

export const dynamic = "force-dynamic";

interface SurveyPageProps {
  params: Promise<{ token: string }>;
  searchParams: Promise<{ sent?: string; error?: string }>;
}

export default async function SurveyPage({
  params,
  searchParams,
}: SurveyPageProps) {
  const token = (await params).token;
  const query = await searchParams;

  let survey;
  try {
    survey = await getPublicSurvey(token);
  } catch {
    notFound();
  }

  const submitted = survey.is_submitted || query.sent === "1";

  return (
    <>
      <SiteHeader />

      <main className="min-h-[70vh] bg-ink text-pearl">
        <section className="border-b border-white/10 px-6 py-14">
          <div className="mx-auto max-w-3xl">
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Tu opinión
            </p>
            <h1 className="mt-3 font-display text-5xl font-semibold md:text-6xl">
              {submitted ? (
                <>
                  Gracias, <em className="italic text-champagne">{survey.client_name}</em>.
                </>
              ) : (
                <>
                  ¿Cómo fue tu <em className="italic text-champagne">experiencia</em>?
                </>
              )}
            </h1>
            <p className="mt-4 max-w-2xl text-sm leading-relaxed text-muted">
              {submitted
                ? "Tu respuesta nos ayuda a seguir cuidando cada detalle."
                : "Cuéntanos cómo te sentiste en tu visita. Solo toma un minuto."}
            </p>
          </div>
        </section>

        <section className="mx-auto max-w-3xl px-6 py-12">
          {submitted ? (
            <div className="rounded-lg border border-gold/30 bg-gold/5 p-8 text-center">
              <p className="font-display text-3xl text-champagne">
                {survey.rating ? `${survey.rating} / 5` : "Respuesta recibida"}
              </p>
              {survey.comment && (
                <p className="mx-auto mt-4 max-w-xl text-sm italic text-muted">
                  “{survey.comment}”
                </p>
              )}
              <p className="mt-6 text-[11px] uppercase tracking-[0.16em] text-muted">
                Gracias por ayudar a Kintsugi Studio
              </p>
            </div>
          ) : (
            <form
              action={submitSurveyAction}
              className="space-y-5 rounded-lg border border-white/10 bg-graphite/20 p-6 md:p-8"
            >
              <input type="hidden" name="token" value={survey.token} />

              {query.error === "1" && (
                <p className="rounded-lg border border-red-400/30 bg-red-400/10 px-4 py-3 text-sm text-red-200">
                  No pudimos enviar tu respuesta. Intenta de nuevo.
                </p>
              )}

              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Calificación
                </span>
                <select
                  name="rating"
                  required
                  defaultValue="5"
                  className="mt-2 w-full rounded-lg border border-white/15 bg-ink px-3 py-3 text-sm text-pearl outline-none focus:border-gold/60"
                >
                  <option value="5">5 — Excelente</option>
                  <option value="4">4 — Muy bueno</option>
                  <option value="3">3 — Bueno</option>
                  <option value="2">2 — Regular</option>
                  <option value="1">1 — Necesita mejorar</option>
                </select>
              </label>

              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Comentario (opcional)
                </span>
                <textarea
                  name="comment"
                  rows={4}
                  maxLength={1000}
                  placeholder="¿Qué fue lo que más te gustó? ¿Qué podemos mejorar?"
                  className="mt-2 w-full rounded-lg border border-white/15 bg-ink px-3 py-3 text-sm text-pearl outline-none focus:border-gold/60"
                />
              </label>

              <button
                type="submit"
                className="w-full rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
              >
                Enviar respuesta
              </button>

              <p className="text-center text-[10px] uppercase tracking-[0.12em] text-muted">
                Respuesta confidencial para Kintsugi Studio
              </p>
            </form>
          )}
        </section>
      </main>

      <SiteFooter />
    </>
  );
}
