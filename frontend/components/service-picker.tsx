"use client";

import { useMemo, useState } from "react";

import type { Service, ServiceCategory } from "@/lib/api";
import { totalReservedMinutes } from "@/lib/booking";
import {
  durationLabel,
  filterServices,
  formatMinutes,
  priceLabel,
  priceSummary,
  sortServicesByPopularity,
  topPopularServices,
} from "@/lib/catalog";

type ServicePickerProps = {
  services: Service[];
  categories: ServiceCategory[];
  selected: Service[];
  onToggle: (service: Service) => void;
  onClear: () => void;
};

type ServiceRowProps = {
  service: Service;
  selected: boolean;
  onToggle: (service: Service) => void;
};

function CheckIcon({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 20 20" fill="none" aria-hidden="true" className={className}>
      <path
        d="m5 10.5 3 3 7-7"
        stroke="currentColor"
        strokeWidth="1.9"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function SearchIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden="true"
      className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted"
    >
      <circle cx="11" cy="11" r="7" stroke="currentColor" strokeWidth="1.7" />
      <path d="m16.5 16.5 4 4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" />
    </svg>
  );
}

function CloseIcon({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" fill="none" aria-hidden="true" className={className}>
      <path d="m4 4 8 8M12 4l-8 8" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
    </svg>
  );
}

function ServiceRow({ service, selected, onToggle }: ServiceRowProps) {
  return (
    <button
      type="button"
      onClick={() => onToggle(service)}
      aria-pressed={selected}
      className={`flex w-full items-center justify-between gap-4 rounded-xl border px-4 py-3 text-left transition ${
        selected
          ? "border-gold bg-gold/10"
          : "border-white/10 bg-graphite/30 hover:border-white/25"
      }`}
    >
      <span className="flex min-w-0 items-center gap-3">
        <span
          className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full border ${
            selected ? "border-gold bg-gold text-ink" : "border-white/25 text-transparent"
          }`}
        >
          <CheckIcon className="h-3.5 w-3.5" />
        </span>
        <span className="min-w-0">
          <span className="block truncate text-sm">{service.name}</span>
          <span className="mt-0.5 block text-xs text-muted">
            {durationLabel(service)} · {service.category}
          </span>
        </span>
      </span>
      <span className="shrink-0 text-right">
        <span className="block text-sm text-champagne">{priceLabel(service)}</span>
        {selected && (
          <span className="text-[10px] uppercase tracking-[0.12em] text-gold">Agregado</span>
        )}
      </span>
    </button>
  );
}

function PopularTile({ service, selected, onToggle }: ServiceRowProps) {
  return (
    <button
      type="button"
      onClick={() => onToggle(service)}
      aria-pressed={selected}
      className={`flex h-full flex-col justify-between gap-3 rounded-xl border p-3 text-left transition ${
        selected
          ? "border-gold bg-gold/10"
          : "border-white/10 bg-graphite/30 hover:border-white/25"
      }`}
    >
      <span className="flex items-start justify-between gap-2">
        <span className="line-clamp-2 text-sm leading-snug">{service.name}</span>
        <span
          className={`mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border ${
            selected ? "border-gold bg-gold text-ink" : "border-white/25 text-transparent"
          }`}
        >
          <CheckIcon className="h-3 w-3" />
        </span>
      </span>
      <span className="flex items-center justify-between gap-2 text-xs">
        <span className="text-muted">{durationLabel(service)}</span>
        <span className="text-champagne">{priceLabel(service)}</span>
      </span>
    </button>
  );
}

export default function ServicePicker({
  services,
  categories,
  selected,
  onToggle,
  onClear,
}: ServicePickerProps) {
  const [query, setQuery] = useState("");
  const [categorySlug, setCategorySlug] = useState("all");
  const [showAll, setShowAll] = useState(false);

  const selectedIds = useMemo(() => new Set(selected.map((service) => service.id)), [selected]);
  const totalMinutes = totalReservedMinutes(selected);

  const filtered = useMemo(() => {
    const scoped = filterServices(
      services,
      query,
      categorySlug === "all" ? null : categorySlug,
    );
    return sortServicesByPopularity(scoped);
  }, [services, query, categorySlug]);

  const hasRealPopularity = useMemo(
    () => services.some((service) => (service.popularity ?? 0) > 0),
    [services],
  );
  const popular = useMemo(
    () =>
      hasRealPopularity
        ? topPopularServices(
            services.filter((service) => (service.popularity ?? 0) > 0),
            6,
          )
        : topPopularServices(services, 6),
    [services, hasRealPopularity],
  );
  const isBrowsing = query.trim().length > 0 || categorySlug !== "all";
  const showPopular = !isBrowsing && popular.length > 0;
  const showFullList = showAll || isBrowsing;
  const popularIds = useMemo(() => new Set(popular.map((service) => service.id)), [popular]);
  const visibleServices = showPopular
    ? filtered.filter((service) => !popularIds.has(service.id))
    : filtered;

  const activeCategory =
    categorySlug === "all"
      ? "Todos los servicios"
      : categories.find((category) => category.slug === categorySlug)?.name ?? "Servicios";

  return (
    <div>
      <div className="relative">
        <SearchIcon />
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Busca por servicio, categoría o detalle…"
          aria-label="Buscar servicios"
          className="w-full rounded-xl border border-white/15 bg-ink/60 py-3 pl-11 pr-10 text-sm text-pearl placeholder:text-muted/70 focus:border-gold focus:outline-none"
        />
        {query && (
          <button
            type="button"
            onClick={() => setQuery("")}
            aria-label="Limpiar búsqueda"
            className="absolute right-3 top-1/2 -translate-y-1/2 rounded-full p-1 text-muted transition hover:text-pearl"
          >
            <CloseIcon className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      <div className="mt-4 flex gap-2 overflow-x-auto pb-1 [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden lg:flex-wrap lg:overflow-visible lg:pb-0">
        <button
          type="button"
          onClick={() => setCategorySlug("all")}
          aria-pressed={categorySlug === "all"}
          className={`shrink-0 rounded-full border px-3 py-1.5 text-[11px] uppercase tracking-[0.1em] transition ${
            categorySlug === "all"
              ? "border-gold bg-gold text-ink"
              : "border-white/15 text-muted hover:border-white/30 hover:text-pearl"
          }`}
        >
          Todos
        </button>
        {categories.map((category) => (
          <button
            key={category.slug}
            type="button"
            onClick={() => setCategorySlug(category.slug)}
            aria-pressed={categorySlug === category.slug}
            className={`shrink-0 rounded-full border px-3 py-1.5 text-[11px] uppercase tracking-[0.1em] transition ${
              categorySlug === category.slug
                ? "border-gold bg-gold text-ink"
                : "border-white/15 text-muted hover:border-white/30 hover:text-pearl"
            }`}
          >
            {category.name}
          </button>
        ))}
      </div>

      {selected.length > 0 && (
        <div className="mt-5 rounded-xl border border-gold/25 bg-gold/[0.06] p-3">
          <div className="flex items-center justify-between gap-3">
            <p className="text-xs text-champagne">
              {selected.length} {selected.length === 1 ? "servicio" : "servicios"} ·{" "}
              {formatMinutes(totalMinutes)}
            </p>
            <button
              type="button"
              onClick={onClear}
              className="text-[10px] uppercase tracking-[0.14em] text-muted transition hover:text-pearl"
            >
              Limpiar
            </button>
          </div>
          <div className="mt-2 flex flex-wrap gap-2">
            {selected.map((service) => (
              <button
                key={service.id}
                type="button"
                onClick={() => onToggle(service)}
                aria-label={`Quitar ${service.name}`}
                className="group inline-flex items-center gap-1.5 rounded-full border border-gold/30 bg-ink/60 px-3 py-1 text-xs text-pearl"
              >
                {service.name}
                <CloseIcon className="h-3 w-3 text-muted group-hover:text-pearl" />
              </button>
            ))}
          </div>
          <p className="mt-2 text-[11px] text-muted">
            Precio estimado: <span className="text-champagne">{priceSummary(selected)}</span>
          </p>
        </div>
      )}

      {showPopular && (
        <section className="mt-6">
          <div className="flex items-baseline justify-between gap-3">
            <h3 className="font-display text-xl text-champagne">
              {hasRealPopularity ? "Más pedidos" : "Sugeridos"}
            </h3>
            <span className="text-[10px] uppercase tracking-[0.16em] text-muted">
              {hasRealPopularity ? "Según reservas" : "Para empezar"}
            </span>
          </div>
          <div className="mt-3 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {popular.map((service) => (
              <PopularTile
                key={service.id}
                service={service}
                selected={selectedIds.has(service.id)}
                onToggle={onToggle}
              />
            ))}
          </div>
        </section>
      )}

      {showFullList ? (
        <section className="mt-6">
          <div className="flex items-baseline justify-between gap-3">
            <h3 className="font-display text-xl text-champagne">{activeCategory}</h3>
            <div className="flex items-center gap-3">
              <span className="text-[10px] uppercase tracking-[0.16em] text-muted">
                {filtered.length} {filtered.length === 1 ? "servicio" : "servicios"}
              </span>
              {showAll && !isBrowsing && (
                <button
                  type="button"
                  onClick={() => setShowAll(false)}
                  className="text-[10px] uppercase tracking-[0.16em] text-muted transition hover:text-pearl"
                >
                  Ocultar
                </button>
              )}
            </div>
          </div>

          {visibleServices.length === 0 ? (
            <p className="mt-4 rounded-xl border border-white/10 px-4 py-6 text-center text-sm text-muted">
              {showPopular
                ? "Los servicios sugeridos ya están arriba. Busca otro o cambia de categoría."
                : "No encontramos servicios con esa búsqueda."}
            </p>
          ) : (
            <div className="mt-3 max-h-[360px] space-y-2 overflow-y-auto pr-1">
              {visibleServices.map((service) => (
                <ServiceRow
                  key={service.id}
                  service={service}
                  selected={selectedIds.has(service.id)}
                  onToggle={onToggle}
                />
              ))}
            </div>
          )}
        </section>
      ) : (
        <button
          type="button"
          onClick={() => setShowAll(true)}
          className="mt-6 w-full rounded-xl border border-white/15 px-4 py-3 text-[11px] font-semibold uppercase tracking-[0.16em] text-champagne transition hover:border-gold"
        >
          Ver todos los servicios ({services.length})
        </button>
      )}
    </div>
  );
}
