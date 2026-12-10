import type { ReactNode } from "react";

import type { Professional, Service } from "@/lib/api";
import { totalReservedMinutes } from "@/lib/booking";
import { durationLabel, formatMinutes, priceLabel, priceSummary } from "@/lib/catalog";
import { formatLongDate, formatTime } from "@/lib/format";

type BookingSummaryProps = {
  services: Service[];
  professional: Professional | null;
  date: string;
  slot: string | null;
  children: ReactNode;
};

export default function BookingSummary({
  services,
  professional,
  date,
  slot,
  children,
}: BookingSummaryProps) {
  const totalMinutes = totalReservedMinutes(services);

  return (
    <aside className="rounded-2xl border border-white/10 bg-graphite/35 p-5">
      <p className="text-[10px] font-semibold uppercase tracking-[0.3em] text-gold">
        Tu reserva
      </p>
      <h2 className="mt-2 font-display text-2xl text-champagne">Resumen</h2>

      {services.length === 0 ? (
        <p className="mt-4 rounded-lg border border-dashed border-white/15 px-3 py-4 text-xs leading-relaxed text-muted">
          Elige uno o varios servicios para ver aquí la duración, el valor estimado y la
          disponibilidad.
        </p>
      ) : (
        <ul className="mt-4 space-y-2.5">
          {services.map((service) => (
            <li key={service.id} className="flex items-start justify-between gap-3 text-sm">
              <span className="min-w-0">
                <span className="block leading-snug">{service.name}</span>
                <span className="text-xs text-muted">{durationLabel(service)}</span>
              </span>
              <span className="shrink-0 text-champagne">{priceLabel(service)}</span>
            </li>
          ))}
        </ul>
      )}

      <dl className="mt-5 space-y-2.5 border-t border-white/10 pt-4 text-sm">
        <div className="flex items-center justify-between gap-3">
          <dt className="text-muted">Especialista</dt>
          <dd className="text-right">{professional?.name ?? "Por elegir"}</dd>
        </div>
        <div className="flex items-center justify-between gap-3">
          <dt className="text-muted">Fecha</dt>
          <dd className="text-right">{date ? formatLongDate(date) : "Por elegir"}</dd>
        </div>
        <div className="flex items-center justify-between gap-3">
          <dt className="text-muted">Hora</dt>
          <dd className="text-right">{slot ? formatTime(slot) : "Por elegir"}</dd>
        </div>
        <div className="flex items-center justify-between gap-3">
          <dt className="text-muted">Duración</dt>
          <dd className="text-right">{formatMinutes(totalMinutes)}</dd>
        </div>
      </dl>

      <div className="mt-4 border-t border-white/10 pt-4">
        <p className="text-[10px] uppercase tracking-[0.2em] text-muted">Total estimado</p>
        <p className="mt-1 font-display text-3xl text-champagne">
          {priceSummary(services)}
        </p>
        <p className="mt-1 text-[11px] leading-relaxed text-muted">
          Puede variar si se agrega un servicio o según la valoración en el salón.
        </p>
      </div>

      <div className="mt-5 space-y-2">{children}</div>

      <ul className="mt-4 space-y-1.5 border-t border-white/10 pt-4 text-[11px] leading-relaxed text-muted">
        <li>Reprogramación hasta 12 h antes.</li>
        <li>Tolerancia de 5 min · garantía de 5 días.</li>
        <li>Abono no reembolsable.</li>
      </ul>
    </aside>
  );
}
