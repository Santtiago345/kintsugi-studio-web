import Link from "next/link";

import StatusSelect from "@/components/status-select";
import { requireStaff } from "@/lib/admin-session";
import { formatCOP, formatLongDate, formatTime, todayInBogota } from "@/lib/format";
import { getAppointments } from "@/lib/server-api";

import { setAppointmentStatus } from "./actions";

export const dynamic = "force-dynamic";

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

interface AgendaPageProps {
  searchParams: Promise<{ date?: string | string[] }>;
}

export default async function AgendaPage({ searchParams }: AgendaPageProps) {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const params = await searchParams;
  const rawDate = typeof params.date === "string" ? params.date : undefined;
  const date = rawDate && ISO_DATE.test(rawDate) ? rawDate : today;

  const appointments = await getAppointments(access, { date });
  const total = appointments.reduce(
    (sum, appointment) =>
      sum +
      (appointment.status === "cancelled"
        ? 0
        : appointment.items.reduce((itemSum, item) => itemSum + item.price, 0)),
    0,
  );

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Agenda
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">
            {formatLongDate(date)}
          </h1>
          <p className="mt-1 text-sm text-muted">
            {appointments.length} {appointments.length === 1 ? "cita" : "citas"} ·{" "}
            {formatCOP(total)} estimados
          </p>
        </div>

        <form method="get" className="flex flex-wrap items-center gap-2">
          <input
            type="date"
            name="date"
            defaultValue={date}
            className="rounded-full border border-white/15 bg-graphite/40 px-4 py-2 text-xs text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
          />
          <button
            type="submit"
            className="rounded-full border border-gold/40 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-champagne hover:bg-gold/10"
          >
            Ver día
          </button>
          <Link
            href="/admin/agenda"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Hoy
          </Link>
        </form>
      </header>

      {appointments.length === 0 ? (
        <p className="rounded-lg border border-dashed border-white/15 px-5 py-12 text-center text-sm text-muted">
          No hay citas para esta fecha.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-white/10">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
              <tr>
                <th className="px-4 py-3 font-semibold">Hora</th>
                <th className="px-4 py-3 font-semibold">Clienta</th>
                <th className="px-4 py-3 font-semibold">Servicios</th>
                <th className="px-4 py-3 font-semibold">Profesional</th>
                <th className="px-4 py-3 font-semibold">Estado</th>
                <th className="px-4 py-3 text-right font-semibold">Total</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/10">
              {appointments.map((appointment) => {
                const appointmentTotal = appointment.items.reduce(
                  (sum, item) => sum + item.price,
                  0,
                );
                return (
                  <tr key={appointment.id} className="align-top">
                    <td className="whitespace-nowrap px-4 py-3 text-champagne">
                      {formatTime(appointment.start_time)}
                      <span className="block text-[10px] text-muted">
                        {formatTime(appointment.end_time)}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <span className="font-medium text-pearl">
                        {appointment.client_name}
                      </span>
                      <span className="block text-[11px] text-muted">
                        {appointment.client_phone || "Sin teléfono"}
                      </span>
                      {appointment.notes && (
                        <span className="mt-1 block max-w-[220px] truncate text-[11px] italic text-muted">
                          {appointment.notes}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-muted">
                      {appointment.items
                        .map((item) => item.service.name)
                        .join(", ") || "—"}
                    </td>
                    <td className="px-4 py-3 text-muted">{appointment.professional}</td>
                    <td className="px-4 py-3">
                      <StatusSelect
                        id={appointment.id}
                        status={appointment.status}
                        action={setAppointmentStatus}
                      />
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                      {formatCOP(appointmentTotal)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
