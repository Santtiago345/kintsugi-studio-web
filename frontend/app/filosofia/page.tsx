import type { Metadata } from "next";
import Link from "next/link";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";

export const metadata: Metadata = {
  title: "Filosofía",
  description:
    "El arte del kintsugi aplicado a la belleza: reparar, iluminar y reconocer tu historia.",
};

const PRINCIPLES = [
  {
    n: "01",
    title: "Escuchamos primero",
    text: "Cada transformación comienza con una valoración honesta. Antes de recomendar, entendemos tu historia, tu rutina y lo que quieres lograr.",
  },
  {
    n: "02",
    title: "Técnica con detalle",
    text: "Productos profesionales, protocolos claros y manos expertas. El lujo está en el cuidado, no en el exceso.",
  },
  {
    n: "03",
    title: "Belleza que dura",
    text: "Acabados pensados para tu día a día, no solo para la foto. Queremos que te reconozcas en el espejo.",
  },
];

const PERSONALITY = ["Lujosa", "Segura", "Femenina", "Cálida", "Transformadora"];

export default function FilosofiaPage() {
  return (
    <>
      <SiteHeader />

      <main className="bg-ink text-pearl">
        <section className="border-b border-white/10 px-6 py-16">
          <div className="mx-auto max-w-6xl">
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Nuestra filosofía
            </p>
            <h1 className="mt-3 max-w-3xl font-display text-5xl font-semibold leading-tight md:text-6xl">
              La belleza <em className="italic text-champagne">de renacer.</em>
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-relaxed text-muted">
              Kintsugi es el arte japonés de reparar una pieza con oro para reconocer el
              valor de su historia. En Kintsugi Studio traducimos esa filosofía a una
              experiencia de belleza, cuidado personal y renovación.
            </p>
          </div>
        </section>

        <section className="mx-auto grid max-w-6xl items-center gap-12 px-6 py-20 md:grid-cols-2">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              El arte de reparar
            </p>
            <h2 className="mt-3 font-display text-4xl font-semibold leading-tight">
              Tus grietas también{" "}
              <em className="italic text-champagne">cuentan tu historia.</em>
            </h2>
            <p className="mt-6 text-base leading-relaxed text-muted">
              No escondemos las marcas: las iluminamos. Creemos que cada persona llega con
              una historia y que el cuidado consciente puede devolverle el brillo sin
              borrar quién es.
            </p>
            <p className="mt-4 text-base leading-relaxed text-muted">
              Por eso trabajamos con valoración previa, técnicas profesionales y una
              atención cercana. El resultado no es una versión distinta de ti: es una
              versión que se siente más tuya.
            </p>
          </div>

          <figure className="relative overflow-hidden rounded-lg border border-gold/30 bg-gradient-to-br from-graphite via-ink to-gold/10 p-10 text-center">
            <img
              src="/kintsugi-logo-principal.svg"
              alt="Kintsugi Studio"
              width={220}
              height={220}
              className="mx-auto w-48"
            />
            <blockquote className="mt-8 font-display text-2xl leading-snug text-champagne">
              “Es momento de reparar tus grietas para que brilles una vez más.”
            </blockquote>
            <figcaption className="mt-4 text-[10px] uppercase tracking-[0.25em] text-gold">
              Slogan oficial
            </figcaption>
          </figure>
        </section>

        <section className="border-y border-white/10 bg-graphite/20">
          <div className="mx-auto grid max-w-6xl gap-10 px-6 py-20 md:grid-cols-[0.8fr_1.2fr]">
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                Nuestra promesa
              </p>
              <h2 className="mt-3 font-display text-4xl font-semibold leading-tight">
                Cercanía, criterio y <em className="italic text-champagne">detalle.</em>
              </h2>
              <p className="mt-5 text-sm leading-relaxed text-muted">
                Acompañamos procesos de transformación para que reconozcas tu belleza,
                fortalezcas tu confianza y vuelvas a brillar.
              </p>
              <ul className="mt-6 flex flex-wrap gap-2">
                {PERSONALITY.map((trait) => (
                  <li
                    key={trait}
                    className="rounded-full border border-gold/30 px-3 py-1 text-[10px] uppercase tracking-[0.14em] text-champagne"
                  >
                    {trait}
                  </li>
                ))}
              </ul>
            </div>

            <div className="grid gap-4 sm:grid-cols-3">
              {PRINCIPLES.map((principle) => (
                <article
                  key={principle.n}
                  className="rounded-lg border border-white/10 bg-ink p-6"
                >
                  <span className="font-display text-xl text-gold">{principle.n}</span>
                  <h3 className="mt-4 font-semibold">{principle.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted">{principle.text}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="bg-champagne text-ink">
          <div className="mx-auto flex max-w-6xl flex-col items-start gap-6 px-6 py-14 md:flex-row md:items-center md:justify-between">
            <h2 className="max-w-2xl font-display text-4xl font-semibold leading-tight">
              Tu historia también merece brillar.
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
