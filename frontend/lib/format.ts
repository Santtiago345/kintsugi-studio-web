export function formatCOP(value: number): string {
  return "$" + value.toLocaleString("es-CO", { maximumFractionDigits: 0 });
}

/** Fecha de hoy (YYYY-MM-DD) en la zona horaria del estudio. */
export function todayInBogota(): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "America/Bogota",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());
}

export function formatLongDate(iso: string): string {
  const date = new Date(`${iso}T12:00:00`);
  return new Intl.DateTimeFormat("es-CO", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(date);
}

export function formatShortDate(iso: string): string {
  const date = new Date(`${iso}T12:00:00`);
  return new Intl.DateTimeFormat("es-CO", {
    weekday: "short",
    day: "numeric",
    month: "short",
  }).format(date);
}

export function formatTime(value: string): string {
  const [hoursRaw, minutesRaw] = value.split(":");
  const hours = Number(hoursRaw);
  const minutes = Number(minutesRaw);
  if (Number.isNaN(hours) || Number.isNaN(minutes)) {
    return value;
  }
  const suffix = hours < 12 ? "a. m." : "p. m.";
  const hour12 = hours % 12 === 0 ? 12 : hours % 12;
  return `${hour12}:${String(minutes).padStart(2, "0")} ${suffix}`;
}

export function formatTimeFromIso(iso: string): string {
  const date = new Date(iso);
  return new Intl.DateTimeFormat("es-CO", {
    timeZone: "America/Bogota",
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
  }).format(date);
}

export const STATUS_STYLES: Record<string, string> = {
  pending: "border-gold/40 bg-gold/10 text-champagne",
  confirmed: "border-emerald-400/30 bg-emerald-400/10 text-emerald-200",
  completed: "border-white/15 bg-white/5 text-pearl",
  cancelled: "border-red-400/30 bg-red-400/10 text-red-200",
  no_show: "border-amber-400/30 bg-amber-400/10 text-amber-200",
};
