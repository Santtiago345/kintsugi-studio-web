import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import LoginForm from "@/components/login-form";
import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";
import { roleHome } from "@/lib/auth";
import { currentUser } from "@/lib/server-api";

export const metadata: Metadata = {
  title: "Iniciar sesión",
  description: "Accede a tu cuenta de Kintsugi Studio.",
};

export const dynamic = "force-dynamic";

interface LoginPageProps {
  searchParams: Promise<{ next?: string | string[] }>;
}

export default async function LoginPage({ searchParams }: LoginPageProps) {
  const user = await currentUser();
  if (user) {
    redirect(roleHome(user.role));
  }

  const params = await searchParams;
  const rawNext = params.next;
  const next = typeof rawNext === "string" && rawNext.startsWith("/") ? rawNext : undefined;

  return (
    <>
      <SiteHeader />

      <main className="gold-glow bg-ink">
        <div className="mx-auto grid min-h-[70vh] max-w-5xl items-center gap-12 px-6 py-20 md:grid-cols-[1fr_0.8fr]">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Tu cuenta
            </p>
            <h1 className="mt-3 font-display text-5xl font-semibold leading-tight text-pearl md:text-6xl">
              Bienvenida de <em className="italic text-champagne">nuevo.</em>
            </h1>
            <p className="mt-5 max-w-md text-base leading-relaxed text-muted">
              Consulta tus próximas citas, revisa tu historial y administra tu cuenta
              en un solo lugar.
            </p>

            <div className="mt-8 hidden rounded-lg border border-white/10 bg-graphite/30 p-6 md:block">
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
                Equipo Kintsugi
              </p>
              <p className="mt-2 text-sm leading-relaxed text-muted">
                Si eres parte del estudio, ingresa con las credenciales que te entregó
                la administración para acceder a la agenda y al panel interno.
              </p>
            </div>
          </div>

          <div className="rounded-lg border border-white/10 bg-ink/80 p-8 shadow-2xl shadow-black/30">
            <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
              Ingreso
            </p>
            <h2 className="mt-2 font-display text-3xl font-semibold text-pearl">
              Iniciar sesión
            </h2>
            <p className="mb-6 mt-2 text-xs leading-relaxed text-muted">
              Usa tu usuario y contraseña. La sesión se mantiene protegida durante 7
              días.
            </p>

            <LoginForm next={next} />

            <p className="mt-6 border-t border-white/10 pt-4 text-center text-[11px] text-muted">
              <Link href="/" className="hover:text-champagne">
                ← Volver al inicio
              </Link>
            </p>
          </div>
        </div>
      </main>

      <SiteFooter />
    </>
  );
}
