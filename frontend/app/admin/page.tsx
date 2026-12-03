import Link from "next/link";

import StatusBadge from "@/components/status-badge";
import { requireStaff } from "@/lib/admin-session";
import { formatCOP, formatLongDate, formatTime, todayInBogota } from "@/lib/format";
import { getAppointments, getDailySummary } from "@/lib/server-api";

export const dynamic = "force-dynamic";

export default async function AdminDashboardPage() {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const [summary, appointments] = await Promise.all([
    getDailySummary(access, today),
    getAppointments(access, { date: today }),
  ]);

  const revenue = appointments
    .filter((appointment) => appointment.status !== "cancelled")
    .reduce(
      (total, appointment) =>
        total + appointment.items.reduce((sum, item) => sum + item.price, 0),
      0,
    );

  const stats = [
    { label: "Citas de hoy", value: String(summary.total), hint: "Agenda del día" },
    {
      label: "Ocupación",
      value: `${Math.round(summary.occupancy_rate * 100)}%`,
      hint: `${summary.occupied_minutes} de ${summary.capacity_minutes} min`,
    },
    {
      label: "Ingresos estimados",
      value: formatCOP(revenue),
      hint: "Sin citas canceladas",
    },
    {
      label: "No asistió",
      value: String(summary.no_show),
      hint: "Requiere seguimiento",
    },
  ];

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Resumen
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">Hoy en el estudio</h1>
          <p className="mt-1 text-sm text-muted">{formatLongDate(today)}</p>
        </div>
        <Link
          href="/admin/agenda"
          className="rounded-full border border-gold/40 px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.16em] text-champagne transition-colors hover:bg-gold/10"
        >
          Ver agenda completa
        </Link>
      </header>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => (
          <article
            key={stat.label}
            className="rounded-lg border border-white/10 bg-graphite/30 p-5"
          >
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted">
              {stat.label}
            </p>
            <p className="mt-3 font-display text-3xl font-semibold text-champagne">
              {stat.value}
            </p>
            <p className="mt-1 text-[11px] text-muted">{stat.hint}</p>
          </article>
        ))}
      </section>

      <section>
        <div className="mb-4 flex items-center justify-between gap-4">
          <h2 className="font-display text-2xl font-semibold">Agenda de hoy</h2>
          <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
            {appointments.length} {appointments.length === 1 ? "cita" : "citas"}
          </span>
        </div>

        {appointments.length === 0 ? (
          <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
            No hay citas registradas para hoy.
          </p>
        ) : (
          <div className="overflow-hidden rounded-lg border border-white/10">
            <table className="w-full text-left text-sm">
              <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                <tr>
                  <th className="px-4 py-3 font-semibold">Hora</th>
                  <th className="px-4 py-3 font-semibold">Clienta</th>
                  <th className="hidden px-4 py-3 font-semibold md:table-cell">
                    Servicios
                  </th>
                  <th className="hidden px-4 py-3 font-semibold sm:table-cell">
                    Profesional
                  </th>
                  <th className="px-4 py-3 font-semibold">Estado</th>
                  <th className="px-4 py-3 text-right font-semibold">Total</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/10">
                {appointments.map((appointment) => {
                  const total = appointment.items.reduce(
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
                      </td>
                      <td className="hidden px-4 py-3 text-muted md:table-cell">
                        {appointment.items
                          .map((item) => item.service.name)
                          .join(", ") || "—"}
                      </td>
                      <td className="hidden px-4 py-3 text-muted sm:table-cell">
                        {appointment.professional}
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge
                          status={appointment.status}
                          label={appointment.status_label}
                        />
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                        {formatCOP(total)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
