import Link from "next/link";

import { requireStaff } from "@/lib/admin-session";
import {
  formatCOP,
  formatLongDate,
  formatShortDate,
  formatTimeFromIso,
  todayInBogota,
} from "@/lib/format";
import {
  getPayables,
  getPayableSummary,
  getSupplierPayments,
  getSuppliers,
  type Payable,
} from "@/lib/server-api";

import {
  createPayableAction,
  createSupplierAction,
  registerSupplierPaymentAction,
} from "./actions";

export const dynamic = "force-dynamic";

const METHOD_LABELS: Record<string, string> = {
  cash: "Efectivo",
  card: "Tarjeta",
  transfer: "Transferencia",
  nequi: "Nequi",
  daviplata: "Daviplata",
};

function addDays(value: string, days: number): string {
  const date = new Date(`${value}T12:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

function statusClass(payable: Payable): string {
  if (payable.status === "paid") {
    return "border-emerald-400/30 bg-emerald-400/10 text-emerald-200";
  }
  if (payable.is_overdue) {
    return "border-red-400/30 bg-red-400/10 text-red-200";
  }
  if (payable.status === "partial") {
    return "border-gold/40 bg-gold/10 text-champagne";
  }
  return "border-white/15 bg-white/5 text-muted";
}

interface ProveedoresPageProps {
  searchParams: Promise<{ payable?: string | string[] }>;
}

export default async function ProveedoresPage({
  searchParams,
}: ProveedoresPageProps) {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const monthStart = `${today.slice(0, 7)}-01`;
  const params = await searchParams;
  const rawPayable = typeof params.payable === "string" ? params.payable : undefined;
  const payableId = rawPayable ? Number(rawPayable) : null;

  const [suppliers, payables, summary, payments] = await Promise.all([
    getSuppliers(access, { is_active: "true" }),
    getPayables(access),
    getPayableSummary(access),
    getSupplierPayments(access, { date_from: monthStart, date_to: today }),
  ]);

  const openPayables = payables.filter(
    (payable) => payable.status !== "paid" && payable.status !== "void",
  );
  const selectedPayable = payableId
    ? openPayables.find((payable) => payable.id === payableId)
    : undefined;

  const cards = [
    {
      label: "Pendiente total",
      value: formatCOP(summary.pending_total),
      hint: `${summary.pending_count} cuentas abiertas`,
    },
    {
      label: "Vencido",
      value: formatCOP(summary.overdue_total),
      hint: `${summary.overdue_count} cuentas por vencer`,
    },
    {
      label: "Vence en 7 días",
      value: formatCOP(summary.due_soon_total),
      hint: "Pagos próximos",
    },
    {
      label: "Pagado este mes",
      value: formatCOP(summary.paid_this_month),
      hint: `${summary.supplier_count} proveedores activos`,
    },
  ];

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            Proveedores
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">
            Cuentas por pagar
          </h1>
          <p className="mt-1 text-sm">{formatLongDate(today)}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            href="/admin/gastos"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Gastos
          </Link>
          <Link
            href="/admin/caja"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Caja
          </Link>
          <Link
            href="/admin/proveedores"
            className="rounded-full border border-gold/40 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-champagne hover:bg-gold/10"
          >
            Actualizar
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
          action={createSupplierAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Nuevo proveedor</h2>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Nombre
            </span>
            <input
              name="name"
              type="text"
              required
              maxLength={160}
              placeholder="Distribuidora Bella"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                NIT / documento
              </span>
              <input
                name="document"
                type="text"
                maxLength={40}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Contacto
              </span>
              <input
                name="contact_name"
                type="text"
                maxLength={120}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Teléfono
              </span>
              <input
                name="phone"
                type="tel"
                maxLength={30}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Correo
              </span>
              <input
                name="email"
                type="email"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Dirección
            </span>
            <input
              name="address"
              type="text"
              maxLength={200}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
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
            Guardar proveedor
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Proveedores activos</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {suppliers.length}
            </span>
          </div>

          {suppliers.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              Aún no hay proveedores registrados.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[560px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Proveedor</th>
                    <th className="px-4 py-3 font-semibold">Contacto</th>
                    <th className="px-4 py-3 font-semibold">Teléfono</th>
                    <th className="px-4 py-3 font-semibold">Correo</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {suppliers.map((supplier) => (
                    <tr key={supplier.id} className="align-top">
                      <td className="px-4 py-3">
                        <span className="text-pearl">{supplier.name}</span>
                        <span className="block text-[11px] text-muted">
                          {supplier.document || "Sin documento"}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-muted">
                        {supplier.contact_name || "—"}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {supplier.phone || "—"}
                      </td>
                      <td className="px-4 py-3 text-muted">{supplier.email || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        {suppliers.length === 0 ? (
          <div className="rounded-lg border border-dashed border-white/15 p-6 text-sm text-muted">
            Registra un proveedor antes de crear una cuenta por pagar.
          </div>
        ) : (
          <form
            action={createPayableAction}
            className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
          >
            <h2 className="font-display text-2xl font-semibold">Nueva cuenta por pagar</h2>

            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Proveedor
              </span>
              <select
                name="supplier"
                required
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              >
                {suppliers.map((supplier) => (
                  <option key={supplier.id} value={supplier.id}>
                    {supplier.name}
                  </option>
                ))}
              </select>
            </label>

            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Concepto
              </span>
              <input
                name="concept"
                type="text"
                required
                maxLength={200}
                placeholder="Tintes, productos, mantenimiento"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Factura
                </span>
                <input
                  name="invoice_number"
                  type="text"
                  maxLength={60}
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
                />
              </label>
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Valor (COP)
                </span>
                <input
                  name="amount"
                  type="number"
                  min={1}
                  step={1}
                  required
                  placeholder="250000"
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
                />
              </label>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Emisión
                </span>
                <input
                  name="issue_date"
                  type="date"
                  defaultValue={today}
                  required
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
                />
              </label>
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Vencimiento
                </span>
                <input
                  name="due_date"
                  type="date"
                  defaultValue={addDays(today, 15)}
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
              Guardar cuenta
            </button>
          </form>
        )}

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Cuentas por pagar</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {payables.length}
            </span>
          </div>

          {payables.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay cuentas por pagar registradas.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[760px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Vence</th>
                    <th className="px-4 py-3 font-semibold">Cuenta</th>
                    <th className="px-4 py-3 text-right font-semibold">Total</th>
                    <th className="px-4 py-3 text-right font-semibold">Saldo</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 text-right font-semibold">Acción</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {payables.map((payable) => (
                    <tr key={payable.id} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {formatShortDate(payable.due_date)}
                      </td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{payable.concept}</span>
                        <span className="block text-[11px] text-muted">
                          {payable.supplier_name}
                          {payable.invoice_number
                            ? ` · ${payable.invoice_number}`
                            : ""}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(payable.amount)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                        {formatCOP(payable.balance)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3">
                        <span
                          className={`rounded-full border px-3 py-1 text-[10px] font-semibold uppercase tracking-[0.1em] ${statusClass(payable)}`}
                        >
                          {payable.is_overdue ? "Vencida" : payable.status_label}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right">
                        {openPayables.some((item) => item.id === payable.id) ? (
                          <Link
                            href={`/admin/proveedores?payable=${payable.id}#registrar-pago`}
                            className="rounded-full border border-gold/40 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-champagne hover:bg-gold/10"
                          >
                            Pagar
                          </Link>
                        ) : (
                          <span className="text-[11px] text-muted">—</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </section>

      <section
        id="registrar-pago"
        className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr] scroll-mt-6"
      >
        {openPayables.length === 0 ? (
          <div className="rounded-lg border border-dashed border-white/15 p-6 text-sm text-muted">
            No hay cuentas abiertas para pagar.
          </div>
        ) : (
          <form
            action={registerSupplierPaymentAction}
            className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
          >
            <h2 className="font-display text-2xl font-semibold">Registrar pago</h2>

            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Cuenta por pagar
              </span>
              <select
                name="payable"
                required
                defaultValue={selectedPayable?.id ?? ""}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              >
                <option value="" disabled>
                  Selecciona una cuenta
                </option>
                {openPayables.map((payable) => (
                  <option key={payable.id} value={payable.id}>
                    {payable.supplier_name} · {payable.concept} · saldo{" "}
                    {formatCOP(payable.balance)}
                  </option>
                ))}
              </select>
            </label>

            <div className="grid gap-4 sm:grid-cols-2">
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
                  defaultValue={selectedPayable?.balance ?? ""}
                  placeholder="50000"
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
                />
              </label>
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Método
                </span>
                <select
                  name="method"
                  defaultValue="transfer"
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
                >
                  {Object.entries(METHOD_LABELS).map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Referencia
              </span>
              <input
                name="reference"
                type="text"
                maxLength={100}
                placeholder="Número de transferencia o comprobante"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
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
              Registrar pago
            </button>
          </form>
        )}

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Pagos del mes</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {payments.length}
            </span>
          </div>

          {payments.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay pagos a proveedores este mes.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[620px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Fecha</th>
                    <th className="px-4 py-3 font-semibold">Cuenta</th>
                    <th className="px-4 py-3 font-semibold">Método</th>
                    <th className="px-4 py-3 text-right font-semibold">Monto</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {payments.map((payment) => (
                    <tr key={payment.id} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {formatShortDate(payment.paid_at.slice(0, 10))}
                        <span className="block text-[11px] text-muted">
                          {formatTimeFromIso(payment.paid_at)}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{payment.payable_label}</span>
                        {payment.reference && (
                          <span className="block text-[11px] text-muted">
                            {payment.reference}
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-muted">{payment.method_label}</td>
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
