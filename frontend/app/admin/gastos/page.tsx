import Link from "next/link";

import { requireStaff } from "@/lib/admin-session";
import {
  formatCOP,
  formatLongDate,
  formatTimeFromIso,
  todayInBogota,
} from "@/lib/format";
import { getExpenses } from "@/lib/server-api";

import { registerExpenseAction } from "./actions";

export const dynamic = "force-dynamic";

const CATEGORIES = [
  { value: "supplies", label: "Insumos y productos" },
  { value: "rent", label: "Arriendo" },
  { value: "utilities", label: "Servicios públicos" },
  { value: "transport", label: "Transporte" },
  { value: "marketing", label: "Marketing" },
  { value: "maintenance", label: "Mantenimiento" },
  { value: "taxes", label: "Impuestos" },
  { value: "other", label: "Otros" },
];

const PAYMENT_METHODS = [
  { value: "cash", label: "Efectivo" },
  { value: "card", label: "Tarjeta" },
  { value: "transfer", label: "Transferencia" },
  { value: "nequi", label: "Nequi" },
  { value: "daviplata", label: "Daviplata" },
];

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

interface GastosPageProps {
  searchParams: Promise<{ date?: string | string[] }>;
}

export default async function GastosPage({ searchParams }: GastosPageProps) {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const params = await searchParams;
  const rawDate = typeof params.date === "string" ? params.date : undefined;
  const date = rawDate && ISO_DATE.test(rawDate) ? rawDate : today;

  const expenses = await getExpenses(access, { date });

  const total = expenses.reduce((sum, expense) => sum + expense.amount, 0);
  const cashTotal = expenses
    .filter((expense) => expense.payment_method === "cash")
    .reduce((sum, expense) => sum + expense.amount, 0);

  const byCategory = expenses.reduce<Record<string, number>>((acc, expense) => {
    acc[expense.category] = (acc[expense.category] ?? 0) + expense.amount;
    return acc;
  }, {});
  const topCategory = Object.entries(byCategory).sort((a, b) => b[1] - a[1])[0];
  const topCategoryLabel =
    CATEGORIES.find((category) => category.value === topCategory?.[0])?.label ??
    "Sin gastos";

  const cards = [
    { label: "Gastos del día", value: formatCOP(total), hint: `${expenses.length} movimientos` },
    { label: "Pagado en efectivo", value: formatCOP(cashTotal), hint: "Afecta el cierre" },
    {
      label: "Categoría principal",
      value: topCategory ? formatCOP(topCategory[1]) : "—",
      hint: topCategoryLabel,
    },
    { label: "Promedio", value: formatCOP(expenses.length ? Math.round(total / expenses.length) : 0), hint: "Por movimiento" },
  ];

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Gastos
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">Gastos por categoría</h1>
          <p className="mt-1 text-sm">{formatLongDate(date)}</p>
          <p className="mt-2 text-[11px] text-muted">
            Los pagos a proveedores se registran en{" "}
            <Link href="/admin/proveedores" className="text-champagne hover:underline">
              Proveedores
            </Link>{" "}
            y también afectan la caja del día.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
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
          </form>
          <Link
            href="/admin/gastos"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Hoy
          </Link>
          <Link
            href={`/admin/caja?date=${date}`}
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Ir a caja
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

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={registerExpenseAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Registrar gasto</h2>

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
              placeholder="63000"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Categoría
            </span>
            <select
              name="category"
              defaultValue="supplies"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            >
              {CATEGORIES.map((category) => (
                <option key={category.value} value={category.value}>
                  {category.label}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Descripción
            </span>
            <input
              name="description"
              type="text"
              required
              maxLength={200}
              placeholder="Tintes, guantes y papel aluminio"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Método de pago
              </span>
              <select
                name="payment_method"
                defaultValue="cash"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              >
                {PAYMENT_METHODS.map((method) => (
                  <option key={method.value} value={method.value}>
                    {method.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Fecha
              </span>
              <input
                name="occurred_on"
                type="date"
                defaultValue={date}
                required
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
              />
            </label>
          </div>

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
            Registrar gasto
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Movimientos</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {expenses.length} {expenses.length === 1 ? "gasto" : "gastos"}
            </span>
          </div>

          {expenses.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay gastos registrados para esta fecha.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[560px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Hora</th>
                    <th className="px-4 py-3 font-semibold">Gasto</th>
                    <th className="px-4 py-3 font-semibold">Categoría</th>
                    <th className="px-4 py-3 font-semibold">Método</th>
                    <th className="px-4 py-3 text-right font-semibold">Monto</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {expenses.map((expense) => (
                    <tr key={expense.id} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3 text-champagne">
                        {formatTimeFromIso(expense.created_at)}
                      </td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{expense.description}</span>
                        {expense.notes && (
                          <span className="mt-1 block max-w-[220px] truncate text-[11px] italic text-muted">
                            {expense.notes}
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-muted">{expense.category_label}</td>
                      <td className="px-4 py-3 text-muted">
                        {expense.payment_method_label}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                        {formatCOP(expense.amount)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {topCategory && (
            <div className="mt-4 rounded-lg border border-white/10 bg-graphite/20 p-4">
              <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted">
                Desglose por categoría
              </p>
              <ul className="mt-3 space-y-2 text-sm">
                {Object.entries(byCategory)
                  .sort((a, b) => b[1] - a[1])
                  .map(([category, amount]) => (
                    <li key={category} className="flex items-center justify-between gap-4">
                      <span className="text-muted">
                        {CATEGORIES.find((item) => item.value === category)?.label ??
                          category}
                      </span>
                      <span className="text-champagne">{formatCOP(amount)}</span>
                    </li>
                  ))}
              </ul>
            </div>
          )}
        </section>
      </section>
    </div>
  );
}
