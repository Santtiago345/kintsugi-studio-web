import type { Metadata } from "next";
import Link from "next/link";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";

export const metadata: Metadata = {
  title: "Galería",
  description:
    "Resultados reales de Kintsugi Studio: color, manicura, pedicura, cejas y maquillaje.",
};

const PIECES = [
  { label: "Balayage", category: "Color" },
  { label: "Semipermanente", category: "Manicura" },
  { label: "Pedicure", category: "Pedicura" },
  { label: "Laminado de cejas", category: "Cejas" },
  { label: "Soft gel", category: "Sistemas" },
  { label: "Maquillaje social", category: "Maquillaje" },
  { label: "Tono plano", category: "Color" },
  { label: "Corte estructural", category: "Cabello" },
  { label: "Nail art", category: "Detalle" },
];

const GRADIENTS = [
  "from-gold/25 via-graphite to-ink",
  "from-champagne/20 via-graphite to-ink",
  "from-graphite via-ink to-gold/15",
  "from-gold/15 via-ink to-champagne/20",
  "from-graphite via-gold/15 to-ink",
  "from-champagne/15 via-graphite to-gold/20",
];

export default function GaleriaPage() {
  return (
    <>
      <SiteHeader />

      <main className="bg-ink text-pearl">
        <section className="border-b border-white/10 px-6 py-16">
          <div className="mx-auto max-w-6xl">
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Galería
            </p>
            <h1 className="mt-3 font-display text-5xl font-semibold md:text-6xl">
              Resultados <em className="italic text-champagne">reales.</em>
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-relaxed text-muted">
              Una muestra de lo que hacemos: color, manicura, pedicura, cejas y
              maquillaje. Cada resultado se publica con autorización de la clienta.
            </p>
          </div>
        </section>

        <section className="mx-auto max-w-6xl px-6 py-16">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
            {PIECES.map((piece, index) => (
              <figure
                key={piece.label}
                className={`group relative flex aspect-square items-end overflow-hidden rounded-lg border border-white/10 bg-gradient-to-br p-5 ${
                  GRADIENTS[index % GRADIENTS.length]
                }`}
              >
                <figcaption>
                  <span className="block text-[9px] uppercase tracking-[0.22em] text-gold">
                    {piece.category}
                  </span>
                  <span className="mt-1 block font-display text-xl text-pearl">
                    {piece.label}
                  </span>
                </figcaption>
              </figure>
            ))}
          </div>

          <p className="mt-6 text-xs leading-relaxed text-muted">
            Las fotografías de resultados reales se publicarán con la autorización de cada
            clienta. Mientras tanto, esta galería muestra el estilo y las áreas del
            estudio.
          </p>
        </section>

        <section className="border-t border-white/10 bg-graphite/20">
          <div className="mx-auto flex max-w-6xl flex-col items-start gap-5 px-6 py-14 md:flex-row md:items-center md:justify-between">
            <div>
              <h2 className="font-display text-3xl font-semibold">
                ¿Quieres ver más resultados?
              </h2>
              <p className="mt-2 text-sm text-muted">
                Publicamos antes y después en Instagram, siempre con autorización.
              </p>
            </div>
            <div className="flex flex-wrap gap-3">
              <a
                href="https://instagram.com/kintsugi_cn"
                className="rounded-full border border-gold/40 px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
              >
                Ver Instagram
              </a>
              <Link
                href="/reservar"
                className="rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
              >
                Reservar mi cita
              </Link>
            </div>
          </div>
        </section>
      </main>

      <SiteFooter />
    </>
  );
}
