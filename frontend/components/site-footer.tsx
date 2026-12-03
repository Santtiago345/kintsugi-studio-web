import Link from "next/link";

export default function SiteFooter() {
  return (
    <footer id="contacto" className="border-t border-white/10 bg-ink">
      <div className="mx-auto grid max-w-6xl gap-10 px-6 py-14 md:grid-cols-[1.4fr_0.8fr_0.9fr_0.9fr]">
        <div>
          <div className="flex items-center gap-3">
            <img
              src="/kintsugi-isotipo.svg"
              alt="Kintsugi Studio"
              width={36}
              height={36}
              className="h-9 w-9"
            />
            <span className="flex flex-col leading-none">
              <span className="font-display text-lg tracking-[0.14em]">KINTSUGI</span>
              <span className="mt-1 text-[8px] font-semibold tracking-[0.42em] text-gold">
                STUDIO
              </span>
            </span>
          </div>
          <p className="mt-5 max-w-xs text-sm leading-relaxed text-muted">
            La belleza de renacer. Estudio de belleza y transformación en Bogotá.
          </p>
        </div>

        <div>
          <h4 className="mb-4 text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
            Explorar
          </h4>
          <ul className="space-y-2 text-sm text-muted">
            <li>
              <Link href="/servicios" className="transition-colors hover:text-pearl">
                Servicios
              </Link>
            </li>
            <li>
              <Link href="/reservar" className="transition-colors hover:text-pearl">
                Reservar
              </Link>
            </li>
            <li>
              <Link href="/filosofia" className="transition-colors hover:text-pearl">
                Filosofía
              </Link>
            </li>
            <li>
              <Link href="/galeria" className="transition-colors hover:text-pearl">
                Galería
              </Link>
            </li>
            <li>
              <Link href="/contacto" className="transition-colors hover:text-pearl">
                Contacto
              </Link>
            </li>
          </ul>
        </div>

        <div>
          <h4 className="mb-4 text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
            Contacto
          </h4>
          <ul className="space-y-2 text-sm text-muted">
            <li>
              <a
                href="https://wa.me/573132065167"
                className="transition-colors hover:text-pearl"
              >
                WhatsApp 313 206 5167
              </a>
            </li>
            <li>
              <a
                href="mailto:kintsugicn@gmail.com"
                className="transition-colors hover:text-pearl"
              >
                kintsugicn@gmail.com
              </a>
            </li>
            <li>Calle 68 sur 78j-28, piso 02 · Bogotá</li>
          </ul>
        </div>

        <div>
          <h4 className="mb-4 text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
            Síguenos
          </h4>
          <ul className="space-y-2 text-sm text-muted">
            <li>
              <a href="https://instagram.com/kintsugi_cn" className="transition-colors hover:text-pearl">
                Instagram @kintsugi_cn
              </a>
            </li>
            <li>
              <a href="https://tiktok.com/@kintsugi_cn" className="transition-colors hover:text-pearl">
                TikTok @kintsugi_cn
              </a>
            </li>
          </ul>
        </div>
      </div>

      <div className="border-t border-white/10 py-6 text-center text-xs text-muted">
        © 2026 Kintsugi Studio · Bogotá, Colombia
      </div>
    </footer>
  );
}
