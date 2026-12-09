import Link from "next/link";

import { requireStaff } from "@/lib/admin-session";
import { formatCOP, formatLongDate, todayInBogota } from "@/lib/format";
import {
  getCommissionAdjustments,
  getProfessionals,
  getSettlementPreviews,
} from "@/lib/server-api";

import {
  paySettlementAction,
  registerAdjustmentAction,
  settleWeekAction,
} from "./actions";

export const dynamic = "force-dynamic";

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

const KIND_LABELS: Record<string, string> = {
  advance: "Anticipo",
  bonus: "Bonificación",
  deduction: "Deducción",
};

function mondayOf(value: string): string {
  const date = new Date(`${value}T12:00:00Z`);
  const offset = (date.getUTCDay() + 6) % 7;
  date.setUTCDate(date.getUTCDate() - offset);
  return date.toISOString().slice(0, 10);
}

function addDays(value: string, days: number): string {
  const date = new Date(`${value}T12:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

interface ComisionesPageProps {
  searchParams: Promise<{ week?: string | string[] }>;
}

export default async function ComisionesPage({ searchParams }: ComisionesPageProps) {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const params = await searchParams;
  const rawWeek = typeof params.week === "string" ? params.week : undefined;
  const weekStart = mondayOf(rawWeek && ISO_DATE.test(rawWeek) ? rawWeek : today);
  const weekEnd = addDays(weekStart, 6);
  const adjustmentDate =
    today >= weekStart && today <= weekEnd ? today : weekStart;

  const [professionals, previews, adjustments] = await Promise.all([
    getProfessionals(access),
    getSettlementPreviews(access, weekStart),
    getCommissionAdjustments(access, { date_from: weekStart, date_to: weekEnd }),
  ]);

  const totals = previews.reduce(
    (acc, item) => ({
      sales: acc.sales + item.sales_total,
      commission: acc.commission + item.commission_amount,
      transport: acc.transport + item.transport_total,
      net: acc.net + item.net_total,
    }),
    { sales: 0, commission: 0, transport: 0, net: 0 },
  );
  const pending = previews.filter((item) => item.settlement_id === null).length;

  const cards = [
    { label: "Ventas de la semana", value: formatCOP(totals.sales), hint: "Citas completadas" },
    { label: "Comisiones", value: formatCOP(totals.commission), hint: "Según tasa por profesional" },
    { label: "Transporte", value: formatCOP(totals.transport), hint: "Días trabajados" },
    { label: "Neto a pagar", value: formatCOP(totals.net), hint: `${pending} por liquidar` },
  ];

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Comisiones
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">Liquidación semanal</h1>
          <p className="mt-1 text-sm">
            {formatLongDate(weekStart)} — {formatLongDate(weekEnd)}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <form method="get" className="flex flex-wrap items-center gap-2">
            <input
              type="date"
              name="week"
              defaultValue={weekStart}
              className="rounded-full border border-white/15 bg-graphite/40 px-4 py-2 text-xs text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
            />
            <button
              type="submit"
              className="rounded-full border border-gold/40 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-champagne hover:bg-gold/10"
            >
              Ver semana
            </button>
          </form>
          <Link
            href="/admin/comisiones"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Semana actual
          </Link>
          <Link
            href="/admin/gastos"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Gastos
          </Link>
        </div>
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

      <section>
        <div className="mb-4 flex items-center justify-between gap-4">
          <h2 className="font-display text-2xl font-semibold">Profesionales</h2>
          <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
            {previews.length} {previews.length === 1 ? "profesional" : "profesionales"}
          </span>
        </div>

        {previews.length === 0 ? (
          <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
            No hay profesionales activos para liquidar.
          </p>
        ) : (
          <div className="overflow-x-auto rounded-lg border border-white/10">
            <table className="w-full min-w-[980px] text-left text-sm">
              <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                <tr>
                  <th className="px-4 py-3 font-semibold">Profesional</th>
                  <th className="px-4 py-3 text-right font-semibold">Estado</th>
                  <th className="px-4 py-3 text-right font-semibold">Ventas</th>
                  <th className="px-4 py-3 text-right font-semibold">Comisión</th>
                  <th className="px-4 py-3 text-right font-semibold">Anticipos</th>
                  <th className="px-4 py-3 text-right font-semibold">Bonos</th>
                  <th className="px-4 py-3 text-right font-semibold">Deducciones</th>
                  <th className="px-4 py-3 text-right font-semibold">Transporte</th>
                  <th className="px-4 py-3 text-right font-semibold">Neto</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/10">
                {previews.map((item) => {
                  const deductions =
                    item.deductions_total + item.supply_expenses_total;
                  return (
                    <tr key={item.professional} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3">
                        <span className="text-pearl">{item.professional_name}</span>
                        <span className="block text-[11px] text-muted">
                          {item.commission_rate}% · {item.transport_days} días
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right">
                        {item.settlement_id === null ? (
                          <form action={settleWeekAction}>
                            <input
                              type="hidden"
                              name="professional"
                              value={item.professional}
                            />
                            <input type="hidden" name="week_start" value={weekStart} />
                            <button
                              type="submit"
                              className="rounded-full border border-gold/40 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-champagne hover:bg-gold/10"
                            >
                              Liquidar
                            </button>
                          </form>
                        ) : item.settlement_status === "paid" ? (
                          <span className="rounded-full border border-emerald-400/30 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-emerald-300">
                            Pagada
                          </span>
                        ) : (
                          <form action={paySettlementAction}>
                            <input
                              type="hidden"
                              name="settlement"
                              value={item.settlement_id}
                            />
                            <button
                              type="submit"
                              className="rounded-full border border-white/15 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-muted hover:text-pearl"
                            >
                              Marcar pagada
                            </button>
                          </form>
                        )}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(item.sales_total)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                        {formatCOP(item.commission_amount)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(item.advances_total)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(item.bonuses_total)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(deductions)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(item.transport_total)}
                      </td>
                      <td
                        className={`whitespace-nowrap px-4 py-3 text-right font-medium ${
                          item.net_total < 0 ? "text-red-300" : "text-champagne"
                        }`}
                      >
                        {formatCOP(item.net_total)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={registerAdjustmentAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Anticipo o ajuste</h2>
          <p className="text-[11px] text-muted">
            Se descuenta o suma en la liquidación de la semana elegida.
          </p>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Profesional
            </span>
            <select
              name="professional"
              required
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            >
              {professionals.map((professional) => (
                <option key={professional.id} value={professional.id}>
                  {professional.name}
                </option>
              ))}
            </select>
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Tipo
              </span>
              <select
                name="kind"
                defaultValue="advance"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              >
                {Object.entries(KIND_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>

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
                placeholder="25000"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Concepto
            </span>
            <input
              name="concept"
              type="text"
              required
              maxLength={200}
              placeholder="Almuerzo, tintes, bono de meta"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Fecha
            </span>
            <input
              name="date"
              type="date"
              defaultValue={adjustmentDate}
              required
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
            />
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

          <button
            type="submit"
            className="w-full rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
          >
            Registrar ajuste
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Ajustes de la semana</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {adjustments.length}
            </span>
          </div>

          {adjustments.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay anticipos, bonos ni deducciones esta semana.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[560px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Fecha</th>
                    <th className="px-4 py-3 font-semibold">Profesional</th>
                    <th className="px-4 py-3 font-semibold">Tipo</th>
                    <th className="px-4 py-3 font-semibold">Concepto</th>
                    <th className="px-4 py-3 text-right font-semibold">Monto</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {adjustments.map((adjustment) => (
                    <tr key={adjustment.id} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {adjustment.date}
                      </td>
                      <td className="px-4 py-3 text-pearl">
                        {adjustment.professional_name}
                      </td>
                      <td className="px-4 py-3 text-muted">{adjustment.kind_label}</td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{adjustment.concept}</span>
                        {adjustment.notes && (
                          <span className="mt-1 block max-w-[220px] truncate text-[11px] italic text-muted">
                            {adjustment.notes}
                          </span>
                        )}
                      </td>
                      <td
                        className={`whitespace-nowrap px-4 py-3 text-right ${
                          adjustment.kind === "bonus"
                            ? "text-emerald-300"
                            : "text-champagne"
                        }`}
                      >
                        {adjustment.kind === "bonus" ? "+" : "−"}
                        {formatCOP(adjustment.amount)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <p className="mt-4 rounded-lg border border-white/10 bg-graphite/20 p-4 text-[11px] leading-relaxed text-muted">
            Regla actual: 55 % por defecto. La tasa se puede ajustar por profesional en el
            admin de Django; el 60 % por implementos propios queda pendiente de confirmar
            con el cliente. Los tintes se descuentan cuando el gasto se atribuye al
            profesional.
          </p>
        </section>
      </section>
    </div>
  );
}
