"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";
import { getCategories, getServices } from "@/lib/api";
import {
  durationLabel,
  groupServicesByCategory,
  isBookableService,
  priceLabel,
  serviceBadge,
  type ServiceGroup,
} from "@/lib/catalog";

export default function ServiciosPage() {
  const [groups, setGroups] = useState<ServiceGroup[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    let active = true;

    async function load() {
      try {
        const [categories, services] = await Promise.all([getCategories(), getServices()]);
        if (active) {
          setGroups(groupServicesByCategory(services, categories));
        }
      } catch {
        if (active) {
          setError(true);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <>
      <SiteHeader />

      <main className="min-h-screen bg-ink text-pearl">
        <section className="border-b border-white/10 px-6 py-16">
          <div className="mx-auto max-w-6xl">
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Catálogo
            </p>
            <h1 className="mt-3 font-display text-5xl font-semibold">Servicios</h1>
            <p className="mt-3 max-w-xl text-sm leading-relaxed text-muted">
              72 servicios en 7 áreas. Elige por categoría o reserva directamente; los
              valores “desde” se confirman en la valoración.
            </p>
            <Link
              href="/reservar"
              className="mt-6 inline-flex rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
            >
              Reservar mi cita
            </Link>
          </div>
        </section>

        <div className="mx-auto max-w-6xl px-6 py-12">
          {loading && <p className="text-muted">Cargando catálogo…</p>}

          {error && (
            <p className="max-w-xl text-sm text-muted">
              No se pudo cargar el catálogo. Intenta de nuevo en unos segundos.
            </p>
          )}

          {!loading &&
            !error &&
            groups.map((group) => (
              <section key={group.slug} className="mb-10">
                <h2 className="mb-4 font-display text-2xl text-champagne">{group.name}</h2>
                <ul className="divide-y divide-white/10 rounded-lg border border-white/10">
                  {group.services.map((service) => (
                    <li
                      key={service.id}
                      className="flex items-center justify-between gap-4 px-4 py-3"
                    >
                      <div>
                        <div className="flex flex-wrap items-center gap-2">
                          <p className="text-sm">{service.name}</p>
                          {serviceBadge(service) && (
                            <span className="rounded-full border border-gold/40 bg-gold/10 px-2 py-0.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-champagne">
                              {serviceBadge(service)}
                            </span>
                          )}
                        </div>
                        <p className="text-xs text-muted">
                          {isBookableService(service)
                            ? durationLabel(service)
                            : "Se agrega o se cotiza en el salón"}
                        </p>
                      </div>
                      <span className="whitespace-nowrap text-sm text-champagne">
                        {priceLabel(service)}
                      </span>
                    </li>
                  ))}
                </ul>
              </section>
            ))}
        </div>
      </main>

      <SiteFooter />
    </>
  );
}
