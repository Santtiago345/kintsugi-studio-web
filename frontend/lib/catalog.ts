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
  if (min >= 60) {
    const hours = Math.floor(min / 60);
    const minutes = min % 60;
    return minutes ? `${hours} h ${minutes} min` : `${hours} h`;
  }
  return `${min} min`;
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
