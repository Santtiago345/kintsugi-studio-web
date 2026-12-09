import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

import LogoutButton from "@/components/logout-button";
import { requireStaff } from "@/lib/admin-session";
import { displayName } from "@/lib/auth";

export const metadata: Metadata = {
  title: "Panel interno",
};

export const dynamic = "force-dynamic";

const NAV = [
  { href: "/admin", label: "Resumen" },
  { href: "/admin/agenda", label: "Agenda" },
  { href: "/admin/clientes", label: "Clientes" },
  { href: "/admin/crm", label: "CRM" },
  { href: "/admin/caja", label: "Caja" },
  { href: "/admin/gastos", label: "Gastos" },
  { href: "/admin/comisiones", label: "Comisiones" },
  { href: "/admin/proveedores", label: "Proveedores" },
  { href: "/admin/inventario", label: "Inventario" },
];

export default async function AdminLayout({ children }: { children: ReactNode }) {
  const { user } = await requireStaff();
  const role = user.role ?? "Equipo";

  return (
    <div className="min-h-screen bg-ink text-pearl md:grid md:grid-cols-[240px_1fr]">
      <aside className="border-b border-white/10 bg-graphite/20 md:flex md:min-h-screen md:flex-col md:border-b-0 md:border-r">
        <div className="flex items-center justify-between gap-4 px-5 py-5 md:block">
          <Link href="/admin" className="flex items-center gap-3">
            <img
              src="/kintsugi-isotipo.svg"
              alt=""
              width={36}
              height={36}
              className="h-9 w-9"
            />
            <span className="flex flex-col leading-none">
              <span className="font-display text-lg tracking-[0.12em]">KINTSUGI</span>
              <span className="mt-1 text-[8px] font-semibold tracking-[0.36em] text-gold">
                STUDIO
              </span>
            </span>
          </Link>
          <div className="md:hidden">
            <LogoutButton />
          </div>
        </div>

        <nav className="flex gap-1 overflow-x-auto px-3 pb-3 md:mt-4 md:flex-col md:overflow-visible">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="whitespace-nowrap rounded-lg px-4 py-2.5 text-[11px] uppercase tracking-[0.12em] text-muted transition-colors hover:bg-white/5 hover:text-pearl"
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="hidden border-t border-white/10 px-5 py-5 md:mt-auto md:block">
          <p className="text-[10px] uppercase tracking-[0.14em] text-gold">{role}</p>
          <p className="mt-1 truncate text-sm text-pearl">{displayName(user)}</p>
          <div className="mt-3 flex items-center justify-between gap-3">
            <Link
              href="/"
              className="text-[10px] uppercase tracking-[0.14em] text-muted hover:text-champagne"
            >
              Ver sitio
            </Link>
            <LogoutButton />
          </div>
        </div>
      </aside>

      <div className="min-w-0">
        <header className="flex items-center justify-between gap-4 border-b border-white/10 px-6 py-4">
          <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-gold">
            Panel interno
          </p>
          <p className="truncate text-xs text-muted">
            {displayName(user)} · {role}
          </p>
        </header>
        <main className="px-6 py-8">{children}</main>
      </div>
    </div>
  );
}
