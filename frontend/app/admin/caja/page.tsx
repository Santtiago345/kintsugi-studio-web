import Link from "next/link";

import { requireStaff } from "@/lib/admin-session";
import {
  formatCOP,
  formatLongDate,
  formatTime,
  formatTimeFromIso,
  todayInBogota,
} from "@/lib/format";
import {
  getAppointments,
  getCashClosings,
  getCashSummary,
  getPayments,
  type Appointment,
} from "@/lib/server-api";

import { closeCashAction, registerPaymentAction } from "./actions";

export const dynamic = "force-dynamic";

const METHOD_LABELS: Record<string, string> = {
  cash: "Efectivo",
  card: "Tarjeta",
  transfer: "Transferencia",
  nequi: "Nequi",
  daviplata: "Daviplata",
};

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

interface CajaPageProps {
  searchParams: Promise<{ date?: string | string[] }>;
}

function appointmentTotal(appointment: Appointment): number {
  return appointment.items.reduce((sum, item) => sum + item.price, 0);
}

export default async function CajaPage({ searchParams }: CajaPageProps) {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const params = await searchParams;
  const rawDate = typeof params.date === "string" ? params.date : undefined;
  const date = rawDate && ISO_DATE.test(rawDate) ? rawDate : today;

  const [summary, payments, appointments, closings] = await Promise.all([
    getCashSummary(access, date),
    getPayments(access, { date }),
    getAppointments(access, { date }),
    getCashClosings(access, { date }),
  ]);

  const closing = closings.find((item) => item.date === date) ?? null;

  const cards = [
    { label: "Total cobrado", value: formatCOP(summary.total), hint: `${summary.count} pagos` },
    { label: "Efectivo", value: formatCOP(summary.by_method.cash ?? 0), hint: "Caja física" },
    {
      label: "Gastos del día",
      value: formatCOP(summary.expenses_total),
      hint:
        summary.supplier_payments_total > 0
          ? `${summary.expense_count} movimientos · incluye proveedores`
          : `${summary.expense_count} movimientos`,
    },
    { label: "Neto", value: formatCOP(summary.net), hint: "Ingresos menos gastos" },
  ];

  const billable = appointments.filter(
    (appointment) => appointment.status !== "cancelled",
  );

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Caja
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">Movimientos del día</h1>
          <p className="mt-1 text-sm">{formatLongDate(date)}</p>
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
            href="/admin/caja"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Hoy
          </Link>
        </form>
      </header>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => (
          <article
            key={card.label}
            className="rounded-lg border border-white/10 bg-graphite/30 p-5"
          >
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted">
              {card.label}
            </p>
            <p className="mt-3 font-display text-3xl font-semibold text-champagne">
              {card.value}
            </p>
            <p className="mt-1 text-[11px] text-muted">{card.hint}</p>
          </article>
        ))}
      </section>

      <section className="rounded-lg border border-white/10 bg-graphite/20 p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="font-display text-2xl font-semibold">Cierre de caja</h2>
            <p className="mt-1 text-sm text-muted">
              {closing ? (
                <>
                  Cierre registrado a las {formatTimeFromIso(closing.closed_at)}. Los
                  movimientos posteriores no modifican el snapshot.
                </>
              ) : (
                <>
                  Efectivo esperado:{" "}
                  <span className="text-champagne">
                    {formatCOP(summary.expected_cash)}
                  </span>
                  {" · "}
                  {formatCOP(summary.cash_income)} en efectivo menos{" "}
                  {formatCOP(summary.cash_expenses)} de gastos en efectivo.
                </>
              )}
            </p>
          </div>
          <Link
            href={`/admin/gastos?date=${date}`}
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Registrar gasto
          </Link>
        </div>

        {closing ? (
          <div className="mt-5 space-y-4">
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
              {[
                { label: "Esperado", value: formatCOP(closing.expected_cash) },
                { label: "Contado", value: formatCOP(closing.counted_cash) },
                {
                  label: closing.difference === 0 ? "Cuadra" : "Diferencia",
                  value: formatCOP(closing.difference),
                  negative: closing.difference < 0,
                },
                {
                  label: "Cerrado por",
                  value: closing.closed_by_name ?? "Equipo",
                  hint: formatTimeFromIso(closing.closed_at),
                },
              ].map((item) => (
                <div
                  key={item.label}
                  className="rounded-lg border border-white/10 bg-ink/40 p-4"
                >
                  <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted">
                    {item.label}
                  </p>
                  <p
                    className={`mt-2 font-display text-2xl font-semibold ${
                      item.negative ? "text-red-300" : "text-champagne"
                    }`}
                  >
                    {item.value}
                  </p>
                  {item.hint && <p className="mt-1 text-[11px] text-muted">{item.hint}</p>}
                </div>
              ))}
            </div>
            {summary.expected_cash !== closing.expected_cash && (
              <p className="rounded-lg border border-amber-400/30 bg-amber-400/10 px-4 py-3 text-xs leading-relaxed text-amber-200">
                El efectivo esperado actual es{" "}
                {formatCOP(summary.expected_cash)}, pero el cierre guardó{" "}
                {formatCOP(closing.expected_cash)}. Revisa pagos, gastos o proveedores
                registrados después del cierre.
              </p>
            )}
            {closing.notes && (
              <p className="rounded-lg border border-white/10 bg-ink/30 px-4 py-3 text-sm italic text-muted">
                {closing.notes}
              </p>
            )}
          </div>
        ) : (
          <form
            action={closeCashAction}
            className="mt-5 grid gap-4 lg:grid-cols-[1fr_1.4fr_auto] lg:items-end"
          >
            <input type="hidden" name="date" value={date} />
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Efectivo contado (COP)
              </span>
              <input
                name="counted_cash"
                type="number"
                min={0}
                step={1}
                required
                defaultValue={Math.max(0, summary.expected_cash)}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Notas del cierre
              </span>
              <input
                name="notes"
                type="text"
                placeholder="Novedades, faltantes o sobrantes"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <button
              type="submit"
              className="rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
            >
              Cerrar caja
            </button>
          </form>
        )}
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={registerPaymentAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Registrar pago</h2>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Monto (COP)
            </span>
            <input
              name="amount"
              type="number"
              min={1}
              step={1}
              required
              placeholder="45000"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Método
            </span>
            <select
              name="method"
              defaultValue="cash"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            >
              {Object.entries(METHOD_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Cita (opcional)
            </span>
            <select
              name="appointment"
              defaultValue=""
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            >
              <option value="">Sin cita asociada</option>
              {billable.map((appointment) => (
                <option key={appointment.id} value={appointment.id}>
                  {formatTime(appointment.start_time)} · {appointment.client_name} ·{" "}
                  {formatCOP(appointmentTotal(appointment))}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Notas
            </span>
            <textarea
              name="notes"
              rows={3}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="flex items-center gap-2 text-sm text-muted">
            <input
              type="checkbox"
              name="mark_completed"
              className="h-4 w-4 accent-[#C9A04A]"
            />
            Marcar la cita como completada
          </label>

          <button
            type="submit"
            className="w-full rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
          >
            Registrar pago
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Pagos registrados</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {payments.length} {payments.length === 1 ? "pago" : "pagos"}
            </span>
          </div>

          {payments.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay pagos registrados para esta fecha.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[560px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Hora</th>
                    <th className="px-4 py-3 font-semibold">Clienta</th>
                    <th className="px-4 py-3 font-semibold">Método</th>
                    <th className="px-4 py-3 font-semibold">Cita</th>
                    <th className="px-4 py-3 text-right font-semibold">Monto</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {payments.map((payment) => (
                    <tr key={payment.id} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3 text-champagne">
                        {formatTimeFromIso(payment.paid_at)}
                      </td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{payment.client_name}</span>
                        {payment.notes && (
                          <span className="mt-1 block max-w-[220px] truncate text-[11px] italic text-muted">
                            {payment.notes}
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-muted">{payment.method_label}</td>
                      <td className="px-4 py-3 text-muted">
                        {payment.appointment_label || "—"}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                        {formatCOP(payment.amount)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </section>
    </div>
  );
}
