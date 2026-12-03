import Link from "next/link";

import ScrollReveal from "@/components/scroll-reveal";
import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";

const FEATURED = [
  {
    name: "Semipermanente",
    detail: "Color de larga duración con acabado natural.",
    duration: "1 h 40 min",
    price: "Desde $45.000",
  },
  {
    name: "Color y balayage",
    detail: "Diseño de color a medida, con diagnóstico previo.",
    duration: "5–7 h",
    price: "Desde $270.000",
  },
  {
    name: "Pedicura semipermanente",
    detail: "Bienestar de pies a cabeza, con técnica e higiene.",
    duration: "1 h 40 min",
    price: "Desde $48.000",
  },
  {
    name: "Laminado de cejas",
    detail: "Diseño que ordena y define la mirada.",
    duration: "40 min",
    price: "$50.000",
  },
];

const PRINCIPLES = [
  {
    n: "01",
    t: "Escuchamos primero",
    d: "Diagnóstico honesto antes de recomendar cualquier servicio.",
  },
  {
    n: "02",
    t: "Técnica con detalle",
    d: "Productos profesionales, protocolos claros y manos expertas.",
  },
  {
    n: "03",
    t: "Belleza que dura",
    d: "Acabados pensados para tu rutina, no solo para la foto.",
  },
];

const GALLERY = [
  "Balayage",
  "Semipermanente",
  "Pedicure",
  "Cejas",
  "Soft gel",
  "Maquillaje",
];

const TESTIMONIALS = [
  {
    quote:
      "Salí sintiéndome yo otra vez. El detalle y el trato hacen toda la diferencia.",
    name: "Camila R.",
    service: "Semipermanente",
  },
  {
    quote:
      "Me explicaron todo antes de tocar mi cabello. El color quedó exactamente como lo soñé.",
    name: "Laura P.",
    service: "Balayage",
  },
  {
    quote:
      "Un espacio cálido, limpio y profesional. Ya tengo mi cita del próximo mes.",
    name: "Daniela C.",
    service: "Pedicure",
  },
];

export default function Home() {
  return (
    <>
      <SiteHeader />
      <ScrollReveal />

      <main>
        {/* Hero */}
        <section className="gold-glow relative overflow-hidden border-b border-white/10">
          <div className="mx-auto grid max-w-6xl items-center gap-12 px-6 py-24 md:grid-cols-[1.1fr_0.9fr] md:py-32">
            <div>
              <p
                data-reveal
                className="text-[11px] font-semibold uppercase tracking-[0.35em] text-gold"
              >
                Bogotá · Belleza y transformación
              </p>
              <h1 className="mt-6 font-display text-5xl font-semibold leading-[0.95] text-pearl md:text-7xl">
                La belleza{" "}
                <em className="italic text-champagne">de renacer.</em>
              </h1>
              <p
                data-reveal
                style={{ transitionDelay: "90ms" }}
                className="mt-6 max-w-md text-base leading-relaxed text-muted"
              >
                Reparar las grietas con oro. Ese es el arte del kintsugi y también
                nuestra forma de acompañarte: una experiencia de belleza cercana,
                profesional y hecha a tu medida.
              </p>
              <div
                data-reveal
                style={{ transitionDelay: "180ms" }}
                className="mt-9 flex flex-wrap gap-3"
              >
                <Link
                  href="/reservar"
                  className="rounded-full bg-gold px-7 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink transition-transform hover:-translate-y-0.5"
                >
                  Reservar mi cita
                </Link>
                <Link
                  href="/servicios"
                  className="rounded-full border border-gold/40 px-7 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne transition-colors hover:bg-gold/10"
                >
                  Ver servicios
                </Link>
              </div>
              <div
                data-reveal
                style={{ transitionDelay: "270ms" }}
                className="mt-12 flex flex-wrap gap-x-8 gap-y-3 border-t border-white/10 pt-6 text-[11px] uppercase tracking-[0.08em] text-muted"
              >
                <span>200+ clientas al mes</span>
                <span>Garantía de 5 días</span>
                <span>7 especialistas</span>
              </div>
            </div>

            <div
              data-reveal
              style={{ transitionDelay: "120ms" }}
              className="relative hidden justify-center md:flex"
            >
              <img
                src="/kintsugi-logo-principal.svg"
                alt="Kintsugi Studio"
                width={300}
                height={300}
                className="w-72 opacity-95"
              />
            </div>
          </div>
        </section>

        {/* Servicios destacados */}
        <section className="mx-auto max-w-6xl px-6 py-20">
          <div data-reveal className="flex items-end justify-between gap-6">
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                Servicios destacados
              </p>
              <h2 className="mt-3 font-display text-4xl font-semibold text-pearl md:text-5xl">
                Lo que más piden <em className="italic text-champagne">nuestras clientas.</em>
              </h2>
            </div>
            <Link
              href="/servicios"
              className="hidden shrink-0 text-[11px] font-semibold uppercase tracking-[0.16em] text-champagne hover:text-pearl md:inline"
            >
              Ver los 72 servicios →
            </Link>
          </div>

          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {FEATURED.map((service, index) => (
              <Link
                key={service.name}
                href="/reservar"
                data-reveal
                style={{ transitionDelay: `${index * 80}ms` }}
                className="group flex flex-col rounded-lg border border-white/10 bg-graphite/40 p-6 transition-colors hover:border-gold/40"
              >
                <h3 className="font-display text-2xl font-semibold text-pearl">
                  {service.name}
                </h3>
                <p className="mt-3 text-sm leading-relaxed text-muted">
                  {service.detail}
                </p>
                <div className="mt-auto flex items-center justify-between border-t border-white/10 pt-4 text-sm">
                  <span className="text-muted">{service.duration}</span>
                  <span className="font-semibold text-champagne">{service.price}</span>
                </div>
              </Link>
            ))}
          </div>
        </section>

        {/* Filosofía */}
        <section id="filosofia" className="border-y border-white/10 bg-graphite/20">
          <div className="mx-auto grid max-w-6xl items-center gap-12 px-6 py-20 md:grid-cols-2">
            <div data-reveal>
              <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                Nuestra filosofía
              </p>
              <h2 className="mt-3 font-display text-4xl font-semibold leading-tight text-pearl md:text-5xl">
                Tus grietas también{" "}
                <em className="italic text-champagne">cuentan tu historia.</em>
              </h2>
              <p className="mt-6 max-w-md text-base leading-relaxed text-muted">
                No escondemos las marcas: las iluminamos. Cada servicio empieza con
                una valoración y termina con un resultado que se siente tuyo.
              </p>
            </div>
            <ul className="space-y-5">
              {PRINCIPLES.map((p, index) => (
                <li
                  key={p.n}
                  data-reveal
                  style={{ transitionDelay: `${index * 90}ms` }}
                  className="flex gap-4"
                >
                  <span className="font-display text-lg text-gold">{p.n}</span>
                  <div>
                    <h3 className="font-semibold text-pearl">{p.t}</h3>
                    <p className="mt-1 text-sm leading-relaxed text-muted">{p.d}</p>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </section>

        {/* Galería */}
        <section id="galeria" className="mx-auto max-w-6xl px-6 py-20">
          <div data-reveal className="flex items-end justify-between gap-6">
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                Galería
              </p>
              <h2 className="mt-3 font-display text-4xl font-semibold text-pearl md:text-5xl">
                Resultados <em className="italic text-champagne">reales.</em>
              </h2>
            </div>
            <a
              href="https://instagram.com/kintsugi_cn"
              className="hidden shrink-0 text-[11px] font-semibold uppercase tracking-[0.16em] text-champagne hover:text-pearl md:inline"
            >
              Ver Instagram →
            </a>
          </div>

          <div className="mt-10 grid grid-cols-2 gap-3 md:grid-cols-3">
            {GALLERY.map((label, i) => (
              <div
                key={label}
                data-reveal
                style={{ transitionDelay: `${Math.min(i * 70, 350)}ms` }}
                className={`flex aspect-square items-end rounded-lg border border-white/10 p-4 ${
                  i % 3 === 0
                    ? "bg-gradient-to-br from-gold/25 via-graphite to-ink"
                    : i % 3 === 1
                      ? "bg-gradient-to-br from-champagne/20 via-graphite to-ink"
                      : "bg-gradient-to-br from-graphite via-ink to-gold/15"
                }`}
              >
                <span className="text-[10px] uppercase tracking-[0.2em] text-pearl/70">
                  {label}
                </span>
              </div>
            ))}
          </div>
        </section>

        {/* Testimonios */}
        <section className="border-t border-white/10 bg-graphite/20">
          <div className="mx-auto max-w-6xl px-6 py-20">
            <p
              data-reveal
              className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold"
            >
              Testimonios
            </p>
            <h2
              data-reveal
              style={{ transitionDelay: "70ms" }}
              className="mt-3 font-display text-4xl font-semibold text-pearl md:text-5xl"
            >
              Historias que <em className="italic text-champagne">brillan.</em>
            </h2>

            <div className="mt-10 grid gap-4 md:grid-cols-3">
              {TESTIMONIALS.map((t, index) => (
                <figure
                  key={t.name}
                  data-reveal
                  style={{ transitionDelay: `${index * 90}ms` }}
                  className="rounded-lg border border-white/10 bg-ink p-6"
                >
                  <div className="text-gold">★★★★★</div>
                  <blockquote className="mt-4 font-display text-xl leading-snug text-champagne">
                    “{t.quote}”
                  </blockquote>
                  <figcaption className="mt-5 text-[11px] uppercase tracking-[0.12em] text-muted">
                    <span className="mr-2 inline-block h-px w-6 bg-gold align-middle" />
                    {t.name} · {t.service}
                  </figcaption>
                </figure>
              ))}
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="bg-champagne text-ink">
          <div
            data-reveal
            className="mx-auto flex max-w-6xl flex-col items-start gap-8 px-6 py-16 md:flex-row md:items-center md:justify-between"
          >
            <div>
              <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                Tu momento
              </p>
              <h2 className="mt-3 max-w-xl font-display text-4xl font-semibold leading-tight md:text-5xl">
                Es momento de reparar tus grietas para que brilles una vez más.
              </h2>
            </div>
            <div className="flex shrink-0 flex-wrap gap-3">
              <Link
                href="/reservar"
                className="rounded-full bg-ink px-7 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
              >
                Reservar ahora
              </Link>
              <a
                href="https://wa.me/573132065167"
                className="rounded-full border border-ink/30 px-7 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
              >
                WhatsApp
              </a>
            </div>
          </div>
        </section>
      </main>

      <SiteFooter />
    </>
  );
}
