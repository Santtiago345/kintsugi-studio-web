import Link from "next/link";
import { notFound } from "next/navigation";

import StatusBadge from "@/components/status-badge";
import { requireStaff } from "@/lib/admin-session";
import {
  formatCOP,
  formatLongDate,
  formatTime,
  todayInBogota,
} from "@/lib/format";
import { getClient, getClientAppointments } from "@/lib/server-api";

import { updateClientAction } from "./actions";

export const dynamic = "force-dynamic";

interface ClientPageProps {
  params: Promise<{ id: string }>;
}

export default async function ClientDetailPage({ params }: ClientPageProps) {
  const { access } = await requireStaff();
  const rawId = (await params).id;
  const id = Number(rawId);

  if (!Number.isInteger(id) || id <= 0) {
    notFound();
  }

  let client;
  try {
    client = await getClient(access, id);
  } catch {
    notFound();
  }

  const appointments = await getClientAppointments(access, id);
  const today = todayInBogota();

  const completed = appointments.filter(
    (appointment) => appointment.status === "completed",
  );
  const upcoming = appointments.filter(
    (appointment) =>
      appointment.date >= today &&
      appointment.status !== "cancelled" &&
      appointment.status !== "completed",
  );
  const totalSpent = completed.reduce(
    (total, appointment) =>
      total + appointment.items.reduce((sum, item) => sum + item.price, 0),
    0,
  );

  const stats = [
    { label: "Citas totales", value: String(appointments.length) },
    { label: "Completadas", value: String(completed.length) },
    { label: "Próximas", value: String(upcoming.length) },
    { label: "Facturado", value: formatCOP(totalSpent) },
  ];

  return (
    <div className="space-y-8">
      <div>
        <Link
          href="/admin/clientes"
          className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted hover:text-champagne"
        >
          ← Clientes
        </Link>
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <h1 className="font-display text-4xl font-semibold">{client.name}</h1>
          <span
            className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.1em] ${
              client.is_active
                ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-200"
                : "border-white/15 bg-white/5 text-muted"
            }`}
          >
            {client.is_active ? "Activa" : "Inactiva"}
          </span>
        </div>
        <p className="mt-1 text-sm text-muted">
          {client.phone || "Sin teléfono"} · {client.email || "Sin correo"}
        </p>
      </div>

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
          </article>
        ))}
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <form
          action={updateClientAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <input type="hidden" name="id" value={client.id} />

          <div className="flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Datos de la ficha</h2>
            <button
              type="submit"
              className="rounded-full bg-gold px-5 py-2 text-[10px] font-semibold uppercase tracking-[0.16em] text-ink"
            >
              Guardar
            </button>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Nombre
            </span>
            <input
              name="name"
              defaultValue={client.name}
              required
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Teléfono
              </span>
              <input
                name="phone"
                defaultValue={client.phone}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Documento
              </span>
              <input
                name="document"
                defaultValue={client.document}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Correo
            </span>
            <input
              name="email"
              type="email"
              defaultValue={client.email}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Cumpleaños
            </span>
            <input
              name="birthday"
              type="date"
              defaultValue={client.birthday ?? ""}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Notas internas
            </span>
            <textarea
              name="notes"
              rows={4}
              defaultValue={client.notes}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="flex items-center gap-2 text-sm text-muted">
            <input
              type="checkbox"
              name="is_active"
              defaultChecked={client.is_active}
              className="h-4 w-4 accent-[#C9A04A]"
            />
            Ficha activa
          </label>

          <p className="text-[11px] text-muted">
            Los cambios se guardan al enviar el formulario.
          </p>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Historial de citas</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {appointments.length} {appointments.length === 1 ? "cita" : "citas"}
            </span>
          </div>

          {appointments.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              Esta ficha aún no tiene citas.
            </p>
          ) : (
            <ol className="space-y-3">
              {appointments.map((appointment) => {
                const total = appointment.items.reduce(
                  (sum, item) => sum + item.price,
                  0,
                );
                return (
                  <li
                    key={appointment.id}
                    className="rounded-lg border border-white/10 bg-graphite/20 p-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <p className="text-sm text-pearl">
                          {formatLongDate(appointment.date)}
                        </p>
                        <p className="text-xs text-champagne">
                          {formatTime(appointment.start_time)} –{" "}
                          {formatTime(appointment.end_time)}
                        </p>
                      </div>
                      <StatusBadge
                        status={appointment.status}
                        label={appointment.status_label}
                      />
                    </div>
                    <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-3 text-xs">
                      <span className="text-muted">
                        {appointment.items
                          .map((item) => item.service.name)
                          .join(", ") || "Sin servicios"}
                      </span>
                      <span className="text-champagne">{formatCOP(total)}</span>
                    </div>
                    <p className="mt-1 text-[11px] text-muted">
                      Profesional: {appointment.professional}
                    </p>
                    {appointment.notes && (
                      <p className="mt-2 text-[11px] italic text-muted">
                        {appointment.notes}
                      </p>
                    )}
                  </li>
                );
              })}
            </ol>
          )}
        </section>
      </section>
    </div>
  );
}
