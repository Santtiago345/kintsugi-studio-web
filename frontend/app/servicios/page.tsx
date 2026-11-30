"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { getCategories, getServices } from "@/lib/api";
import {
  durationLabel,
  groupServicesByCategory,
  priceLabel,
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
    <main className="min-h-screen bg-ink text-pearl">
      <header className="border-b border-white/10 px-8 py-8">
        <Link href="/" className="text-xs uppercase tracking-[0.2em] text-gold">
          ← Kintsugi Studio
        </Link>
        <h1 className="mt-4 font-display text-5xl font-medium">Servicios</h1>
        <p className="mt-2 text-sm text-muted">
          72 servicios en 7 áreas · catálogo servido por la API.
        </p>
      </header>

      <div className="mx-auto max-w-5xl px-8 py-10">
        {loading && <p className="text-muted">Cargando catálogo…</p>}

        {error && (
          <p className="max-w-xl text-sm text-muted">
            No se pudo cargar el catálogo. Verifica que la API esté corriendo en{" "}
            <code className="text-champagne">localhost:8000</code> (backend) y que la variable{" "}
            <code className="text-champagne">NEXT_PUBLIC_API_URL</code> apunte a ella.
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
                      <p className="text-sm">{service.name}</p>
                      <p className="text-xs text-muted">{durationLabel(service)}</p>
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
  );
}
