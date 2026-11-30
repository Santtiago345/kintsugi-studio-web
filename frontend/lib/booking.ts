import type { Service } from "./api";

/**
 * Duración que la agenda reserva para un servicio: el límite superior si hay
 * rango, si no la duración fija. Refleja la regla del backend (reserved_duration).
 */
export function reservedMinutes(service: Service): number {
  return service.duration_max ?? service.duration_min ?? 0;
}

export function totalReservedMinutes(services: Service[]): number {
  return services.reduce((sum, service) => sum + reservedMinutes(service), 0);
}
