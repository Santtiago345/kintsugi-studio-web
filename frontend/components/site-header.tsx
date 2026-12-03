import Link from "next/link";

const NAV = [
  { href: "/", label: "Inicio" },
  { href: "/servicios", label: "Servicios" },
  { href: "/filosofia", label: "Filosofía" },
  { href: "/galeria", label: "Galería" },
  { href: "/contacto", label: "Contacto" },
];

export default function SiteHeader() {
  return (
    <header className="sticky top-0 z-50 border-b border-white/10 bg-ink/85 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center gap-8 px-6 py-4">
        <Link href="/" className="flex items-center gap-3">
          <img
            src="/kintsugi-isotipo.svg"
            alt=""
            width={40}
            height={40}
            className="h-10 w-10"
          />
          <span className="flex flex-col leading-none">
            <span className="font-display text-xl tracking-[0.14em] text-pearl">
              KINTSUGI
            </span>
            <span className="mt-1 text-[9px] font-semibold tracking-[0.42em] text-gold">
              STUDIO
            </span>
          </span>
        </Link>

        <nav className="ml-auto hidden items-center gap-7 md:flex">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="text-[11px] uppercase tracking-[0.14em] text-muted transition-colors hover:text-pearl"
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="ml-auto flex items-center gap-5 md:ml-0">
          <Link
            href="/login"
            className="hidden text-[11px] uppercase tracking-[0.14em] text-muted transition-colors hover:text-pearl md:inline"
          >
            Ingresar
          </Link>
          <Link
            href="/reservar"
            className="hidden rounded-full bg-gold px-6 py-2.5 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink transition-transform hover:-translate-y-0.5 md:inline-flex"
          >
            Reservar
          </Link>
        </div>
      </div>
    </header>
  );
}
