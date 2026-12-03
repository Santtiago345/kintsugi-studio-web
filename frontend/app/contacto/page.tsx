import type { Metadata } from "next";
import Link from "next/link";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";

export const metadata: Metadata = {
  title: "Contacto",
  description:
    "Visítanos en Bogotá o escríbenos por WhatsApp para reservar tu cita en Kintsugi Studio.",
};

const MAPS_URL =
  "https://www.google.com/maps/search/?api=1&query=Calle+68+sur+78j-28+Bogota";

export default function ContactoPage() {
  return (
    <>
      <SiteHeader />

      <main className="bg-ink text-pearl">
        <section className="border-b border-white/10 px-6 py-16">
          <div className="mx-auto max-w-6xl">
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Contacto
            </p>
            <h1 className="mt-3 font-display text-5xl font-semibold md:text-6xl">
              Hablemos de <em className="italic text-champagne">tu próximo look.</em>
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-relaxed text-muted">
              Escríbenos por WhatsApp para resolver dudas o reservar. También puedes
              visitarnos en el estudio, siempre con cita previa.
            </p>
          </div>
        </section>

        <section className="mx-auto grid max-w-6xl gap-6 px-6 py-16 md:grid-cols-[0.9fr_1.1fr]">
          <div className="space-y-4">
            <div className="rounded-lg border border-white/10 bg-graphite/30 p-6">
              <h2 className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
                WhatsApp
              </h2>
              <a
                href="https://wa.me/573132065167"
                className="mt-2 block font-display text-2xl text-pearl hover:text-champagne"
              >
                313 206 5167
              </a>
              <p className="mt-1 text-xs text-muted">Canal principal de atención.</p>
            </div>

            <div className="rounded-lg border border-white/10 bg-graphite/30 p-6">
              <h2 className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
                Correo
              </h2>
              <a
                href="mailto:kintsugicn@gmail.com"
                className="mt-2 block text-lg text-pearl hover:text-champagne"
              >
                kintsugicn@gmail.com
              </a>
            </div>

            <div className="rounded-lg border border-white/10 bg-graphite/30 p-6">
              <h2 className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
                Estudio
              </h2>
              <p className="mt-2 text-lg text-pearl">
                Calle 68 sur 78j-28, piso 02
              </p>
              <p className="text-sm text-muted">Bogotá, Colombia</p>
              <a
                href={MAPS_URL}
                target="_blank"
                rel="noreferrer"
                className="mt-3 inline-block text-[11px] font-semibold uppercase tracking-[0.16em] text-champagne hover:text-pearl"
              >
                Abrir en Google Maps →
              </a>
            </div>

            <div className="rounded-lg border border-white/10 bg-graphite/30 p-6">
              <h2 className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
                Horario
              </h2>
              <p className="mt-2 text-sm text-muted">
                Atención con cita previa · 8:00 a. m. – 7:00 p. m.
              </p>
              <p className="mt-1 text-xs text-muted">
                La disponibilidad varía según cada especialista.
              </p>
            </div>
          </div>

          <div className="overflow-hidden rounded-lg border border-white/10 bg-graphite/30">
            <iframe
              title="Mapa de Kintsugi Studio"
              src="https://www.google.com/maps?q=Calle%2068%20sur%2078j-28%2C%20Bogot%C3%A1&output=embed"
              className="h-full min-h-[420px] w-full"
              loading="lazy"
              referrerPolicy="no-referrer-when-downgrade"
            />
          </div>
        </section>

        <section className="bg-champagne text-ink">
          <div className="mx-auto flex max-w-6xl flex-col items-start gap-5 px-6 py-14 md:flex-row md:items-center md:justify-between">
            <h2 className="max-w-2xl font-display text-4xl font-semibold leading-tight">
              Reserva tu espacio y vive tu momento de transformación.
            </h2>
            <Link
              href="/reservar"
              className="rounded-full bg-ink px-7 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
            >
              Reservar mi cita
            </Link>
          </div>
        </section>
      </main>

      <SiteFooter />
    </>
  );
}
