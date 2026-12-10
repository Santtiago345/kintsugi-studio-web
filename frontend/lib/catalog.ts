import { reservedMinutes } from "./booking";
import { formatCOP } from "./format";
import type { Service, ServiceCategory } from "./api";

export interface ServiceGroup {
  slug: string;
  name: string;
  services: Service[];
}

export function groupServicesByCategory(
  services: Service[],
  categories: ServiceCategory[],
): ServiceGroup[] {
  const order = new Map(categories.map((category) => [category.slug, category.order]));
  const bySlug = new Map<string, ServiceGroup>();

  for (const service of services) {
    let group = bySlug.get(service.category_slug);
    if (!group) {
      group = { slug: service.category_slug, name: service.category, services: [] };
      bySlug.set(service.category_slug, group);
    }
    group.services.push(service);
  }

  return [...bySlug.values()].sort(
    (a, b) => (order.get(a.slug) ?? 99) - (order.get(b.slug) ?? 99),
  );
}

export function priceLabel(service: Service): string {
  const base = formatCOP(service.price);
  if (service.price_type === "from") {
    return `Desde ${base}`;
  }
  if (service.price_type === "range" && service.price_max != null) {
    return `${base} – ${formatCOP(service.price_max)}`;
  }
  return base;
}

export function durationLabel(service: Service): string {
  if (service.duration_min == null) {
    return "—";
  }
  const min = service.duration_min;
  const max = service.duration_max;
  if (max != null && max !== min) {
    return `${min}–${max} min`;
  }
  return formatMinutes(min);
}

/** Duración legible para totales de varios servicios. */
export function formatMinutes(total: number): string {
  if (!Number.isFinite(total) || total <= 0) {
    return "0 min";
  }
  const hours = Math.floor(total / 60);
  const minutes = total % 60;
  if (hours === 0) {
    return `${minutes} min`;
  }
  if (minutes === 0) {
    return `${hours} h`;
  }
  return `${hours} h ${minutes} min`;
}

/**
 * Un servicio solo se puede reservar en línea si tiene duración y precio.
 * Los adicionales (sin duración) y las promociones de $0 se cotizan en el salón.
 */
export function isBookableService(service: Service): boolean {
  return service.is_active && service.price > 0 && reservedMinutes(service) > 0;
}

/** Etiqueta para los servicios que no se reservan en línea. */
export function serviceBadge(service: Service): string | null {
  if (service.price <= 0) {
    return "Promoción";
  }
  if (reservedMinutes(service) <= 0) {
    return "Adicional";
  }
  return null;
}

/** Normaliza tildes y mayúsculas para buscar sin exigir la escritura exacta. */
export function normalizeSearch(value: string): string {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}

export function filterServices(
  services: Service[],
  query: string,
  categorySlug: string | null,
): Service[] {
  const needle = normalizeSearch(query);

  return services.filter((service) => {
    if (categorySlug && service.category_slug !== categorySlug) {
      return false;
    }
    if (!needle) {
      return true;
    }
    const haystack = normalizeSearch(
      `${service.name} ${service.category} ${service.description} ${service.notes}`,
    );
    return haystack.includes(needle);
  });
}

/** Los más reservados primero; el nombre desempata para que el orden sea estable. */
export function sortServicesByPopularity(services: Service[]): Service[] {
  return [...services].sort(
    (a, b) =>
      (b.popularity ?? 0) - (a.popularity ?? 0) ||
      a.name.localeCompare(b.name, "es"),
  );
}

export function topPopularServices(services: Service[], limit = 6): Service[] {
  return sortServicesByPopularity(services).slice(0, limit);
}

/**
 * Total estimado de una selección. Si hay rangos muestra mínimo–máximo; si hay
 * precios "desde", lo aclara; si todo es fijo, muestra una sola cifra.
 */
export function priceSummary(services: Service[]): string {
  if (services.length === 0) {
    return "$0";
  }

  let minimum = 0;
  let maximum = 0;
  let hasRange = false;
  let hasFrom = false;

  for (const service of services) {
    minimum += service.price;
    maximum +=
      service.price_type === "range" && service.price_max != null
        ? service.price_max
        : service.price;
    if (service.price_type === "range") {
      hasRange = true;
    }
    if (service.price_type === "from") {
      hasFrom = true;
    }
  }

  if (hasRange) {
    return `${formatCOP(minimum)} – ${formatCOP(maximum)}`;
  }
  if (hasFrom) {
    return `Desde ${formatCOP(minimum)}`;
  }
  return formatCOP(minimum);
}
