import Link from "next/link";

import { requireStaff } from "@/lib/admin-session";
import {
  formatCOP,
  formatLongDate,
  formatShortDate,
  todayInBogota,
} from "@/lib/format";
import {
  getCampaigns,
  getClients,
  getClientSegments,
  getGiftCards,
  getReferrals,
  getSurveys,
} from "@/lib/server-api";

import {
  convertReferralAction,
  createCampaignAction,
  createGiftCardAction,
  createReferralAction,
  createSurveyAction,
  redeemGiftCardAction,
  rewardReferralAction,
} from "./actions";

export const dynamic = "force-dynamic";

const SEGMENTS = [
  { value: "new", label: "Nuevos" },
  { value: "frequent", label: "Frecuentes" },
  { value: "inactive", label: "Inactivos" },
  { value: "birthday", label: "Cumpleaños" },
  { value: "high_value", label: "Alto valor" },
];

const CHANNELS = [
  { value: "whatsapp", label: "WhatsApp" },
  { value: "email", label: "Correo" },
];

function addDays(value: string, days: number): string {
  const date = new Date(`${value}T12:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

function statusClass(status: string): string {
  if (status === "converted" || status === "rewarded" || status === "active") {
    return "border-emerald-400/30 bg-emerald-400/10 text-emerald-200";
  }
  if (status === "cancelled" || status === "expired") {
    return "border-red-400/30 bg-red-400/10 text-red-200";
  }
  if (status === "redeemed") {
    return "border-white/15 bg-white/5 text-muted";
  }
  return "border-gold/40 bg-gold/10 text-champagne";
}

interface CrmPageProps {
  searchParams: Promise<{ segment?: string | string[] }>;
}

export default async function CrmPage({ searchParams }: CrmPageProps) {
  const { access } = await requireStaff();

  const today = todayInBogota();
  const params = await searchParams;
  const rawSegment = typeof params.segment === "string" ? params.segment : "new";
  const segment = SEGMENTS.some((item) => item.value === rawSegment)
    ? rawSegment
    : "new";

  const [clients, summary, referrals, giftCards, surveys, campaigns] =
    await Promise.all([
      getClients(access),
      getClientSegments(access, segment),
      getReferrals(access),
      getGiftCards(access),
      getSurveys(access),
      getCampaigns(access),
    ]);

  const activeClients = clients.filter((client) => client.is_active);
  const activeGiftCards = giftCards.filter(
    (card) => card.status === "active" && card.balance > 0,
  );
  const averageRating = (() => {
    const rated = surveys.filter((survey) => survey.rating !== null);
    if (rated.length === 0) return "—";
    const total = rated.reduce((sum, survey) => sum + (survey.rating ?? 0), 0);
    return `${(total / rated.length).toFixed(1)} / 5`;
  })();

  const segmentLabel =
    SEGMENTS.find((item) => item.value === segment)?.label ?? "Nuevos";

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
            CRM
          </p>
          <h1 className="mt-2 font-display text-4xl font-semibold">
            Clientes y campañas
          </h1>
          <p className="mt-1 text-sm">{formatLongDate(today)}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Link
            href="/admin/clientes"
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted hover:text-pearl"
          >
            Fichas
          </Link>
          <Link
            href="/admin/crm"
            className="rounded-full border border-gold/40 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-champagne hover:bg-gold/10"
          >
            Actualizar
          </Link>
        </div>
      </header>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
        {SEGMENTS.map((item) => (
          <Link
            key={item.value}
            href={`/admin/crm?segment=${item.value}`}
            className={`rounded-lg border p-5 transition-colors ${
              segment === item.value
                ? "border-gold/50 bg-gold/10"
                : "border-white/10 bg-graphite/30 hover:border-gold/30"
            }`}
          >
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted">
              {item.label}
            </p>
            <p className="mt-3 font-display text-3xl font-semibold text-champagne">
              {summary.counts[item.value] ?? 0}
            </p>
            <p className="mt-1 text-[11px] text-muted">
              {item.value === "birthday" ? "Próximos 7 días" : "Clientes activos"}
            </p>
          </Link>
        ))}
      </section>

      <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">
              Segmento: {segmentLabel}
            </h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {summary.clients.length} clientes
            </span>
          </div>

          {summary.clients.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay clientes en este segmento.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[640px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Clienta</th>
                    <th className="px-4 py-3 font-semibold">Teléfono</th>
                    <th className="px-4 py-3 text-right font-semibold">Visitas 90d</th>
                    <th className="px-4 py-3 font-semibold">Última visita</th>
                    <th className="px-4 py-3 text-right font-semibold">Gasto 12m</th>
                    <th className="px-4 py-3 font-semibold">Cumpleaños</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {summary.clients.map((client) => (
                    <tr key={client.id} className="align-top">
                      <td className="px-4 py-3">
                        <Link
                          href={`/admin/clientes/${client.id}`}
                          className="text-pearl hover:text-champagne"
                        >
                          {client.name}
                        </Link>
                        <span className="block text-[11px] text-muted">
                          {client.email || "Sin correo"}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {client.phone || "—"}
                      </td>
                      <td className="px-4 py-3 text-right text-champagne">
                        {client.completed_90d}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {client.last_completed
                          ? formatShortDate(client.last_completed)
                          : "—"}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(client.total_spent_12m)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {client.next_birthday
                          ? formatShortDate(client.next_birthday)
                          : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Cumpleaños</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {summary.birthday_upcoming.length}
            </span>
          </div>

          {summary.birthday_upcoming.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              No hay cumpleaños en los próximos 7 días.
            </p>
          ) : (
            <ul className="space-y-2">
              {summary.birthday_upcoming.map((client) => (
                <li
                  key={client.id}
                  className="rounded-lg border border-gold/20 bg-gold/5 p-4"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <Link
                        href={`/admin/clientes/${client.id}`}
                        className="text-sm text-pearl hover:text-champagne"
                      >
                        {client.name}
                      </Link>
                      <p className="mt-1 text-[11px] text-muted">
                        {client.phone || "Sin teléfono"}
                      </p>
                    </div>
                    <span className="text-[11px] text-champagne">
                      {client.next_birthday
                        ? formatShortDate(client.next_birthday)
                        : "—"}
                    </span>
                  </div>
                  <p className="mt-2 text-[10px] uppercase tracking-[0.1em] text-gold">
                    Bono del 10 % en la semana
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={createReferralAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Nuevo referido</h2>
          <p className="text-[11px] text-muted">
            $5.000 por referido convertido y $20.000 al llegar a tres.
          </p>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Clienta que refiere
            </span>
            <select
              name="referrer"
              required
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            >
              {activeClients.map((client) => (
                <option key={client.id} value={client.id}>
                  {client.name}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Nombre del referido
            </span>
            <input
              name="referred_name"
              type="text"
              required
              maxLength={120}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Teléfono
              </span>
              <input
                name="referred_phone"
                type="tel"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Correo
              </span>
              <input
                name="referred_email"
                type="email"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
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
            Guardar referido
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Referidos</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {referrals.length}
            </span>
          </div>

          {referrals.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              Aún no hay referidos registrados.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[720px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Refiere</th>
                    <th className="px-4 py-3 font-semibold">Referido</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 text-right font-semibold">Premio</th>
                    <th className="px-4 py-3 text-right font-semibold">Acción</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {referrals.map((referral) => (
                    <tr key={referral.id} className="align-top">
                      <td className="px-4 py-3 text-pearl">
                        {referral.referrer_name}
                      </td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{referral.referred_name}</span>
                        <span className="block text-[11px] text-muted">
                          {referral.referred_phone || "Sin teléfono"}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3">
                        <span
                          className={`rounded-full border px-3 py-1 text-[10px] font-semibold uppercase tracking-[0.1em] ${statusClass(referral.status)}`}
                        >
                          {referral.status_label}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-champagne">
                        {formatCOP(referral.total_reward)}
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right">
                        {referral.status === "pending" ? (
                          <form action={convertReferralAction}>
                            <input type="hidden" name="id" value={referral.id} />
                            <button
                              type="submit"
                              className="rounded-full border border-gold/40 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-champagne hover:bg-gold/10"
                            >
                              Convertir
                            </button>
                          </form>
                        ) : referral.status === "converted" ? (
                          <form action={rewardReferralAction}>
                            <input type="hidden" name="id" value={referral.id} />
                            <button
                              type="submit"
                              className="rounded-full border border-white/15 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-muted hover:text-pearl"
                            >
                              Recompensar
                            </button>
                          </form>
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

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={createGiftCardAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Nueva tarjeta de regalo</h2>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Valor (COP)
              </span>
              <input
                name="initial_amount"
                type="number"
                min={1}
                step={1}
                required
                placeholder="100000"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Vence
              </span>
              <input
                name="expires_at"
                type="date"
                defaultValue={addDays(today, 90)}
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
              />
            </label>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Para
            </span>
            <input
              name="recipient_name"
              type="text"
              required
              maxLength={120}
              placeholder="Nombre de quien recibe"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Teléfono
              </span>
              <input
                name="recipient_phone"
                type="tel"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Correo
              </span>
              <input
                name="recipient_email"
                type="email"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              />
            </label>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Compra
            </span>
            <input
              name="purchaser_name"
              type="text"
              maxLength={120}
              placeholder="Quién la compra (opcional)"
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
            Crear tarjeta
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Tarjetas de regalo</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {giftCards.length}
            </span>
          </div>

          {giftCards.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              Aún no hay tarjetas de regalo.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[640px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Código</th>
                    <th className="px-4 py-3 font-semibold">Para</th>
                    <th className="px-4 py-3 text-right font-semibold">Saldo</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 font-semibold">Vence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {giftCards.map((card) => (
                    <tr key={card.id} className="align-top">
                      <td className="whitespace-nowrap px-4 py-3 font-mono text-champagne">
                        {card.code}
                      </td>
                      <td className="px-4 py-3">
                        <span className="text-pearl">{card.recipient_name}</span>
                        <span className="block text-[11px] text-muted">
                          {card.recipient_phone || card.recipient_email || "Sin contacto"}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-right text-muted">
                        {formatCOP(card.balance)}
                        <span className="block text-[10px] text-muted">
                          de {formatCOP(card.initial_amount)}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3">
                        <span
                          className={`rounded-full border px-3 py-1 text-[10px] font-semibold uppercase tracking-[0.1em] ${statusClass(card.status)}`}
                        >
                          {card.is_expired ? "Vencida" : card.status_label}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {card.expires_at ? formatShortDate(card.expires_at) : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {activeGiftCards.length > 0 && (
            <form
              action={redeemGiftCardAction}
              className="mt-4 grid gap-4 rounded-lg border border-white/10 bg-graphite/20 p-4 sm:grid-cols-[1.2fr_0.6fr_auto] sm:items-end"
            >
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Redimir tarjeta
                </span>
                <select
                  name="gift_card"
                  required
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
                >
                  {activeGiftCards.map((card) => (
                    <option key={card.id} value={card.id}>
                      {card.code} · {card.recipient_name} · {formatCOP(card.balance)}
                    </option>
                  ))}
                </select>
              </label>
              <label className="block">
                <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                  Monto
                </span>
                <input
                  name="amount"
                  type="number"
                  min={1}
                  step={1}
                  required
                  placeholder="30000"
                  className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
                />
              </label>
              <button
                type="submit"
                className="rounded-full bg-gold px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink"
              >
                Redimir
              </button>
            </form>
          )}
        </section>
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={createSurveyAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Nueva encuesta</h2>
          <p className="text-[11px] text-muted">
            Genera un enlace público para que la clienta califique el servicio.
          </p>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Clienta
            </span>
            <select
              name="client"
              required
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            >
              {activeClients.map((client) => (
                <option key={client.id} value={client.id}>
                  {client.name}
                </option>
              ))}
            </select>
          </label>

          <button
            type="submit"
            className="w-full rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
          >
            Crear encuesta
          </button>

          <div className="rounded-lg border border-white/10 bg-ink/30 p-4 text-[11px] text-muted">
            Promedio actual: <span className="text-champagne">{averageRating}</span>
          </div>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Encuestas</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {surveys.length}
            </span>
          </div>

          {surveys.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              Aún no hay encuestas.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[620px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Clienta</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 text-right font-semibold">Calificación</th>
                    <th className="px-4 py-3 font-semibold">Comentario</th>
                    <th className="px-4 py-3 text-right font-semibold">Enlace</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {surveys.map((survey) => (
                    <tr key={survey.id} className="align-top">
                      <td className="px-4 py-3 text-pearl">{survey.client_name}</td>
                      <td className="px-4 py-3 text-muted">
                        {survey.is_submitted ? "Respondida" : "Pendiente"}
                      </td>
                      <td className="px-4 py-3 text-right text-champagne">
                        {survey.rating ? `${survey.rating} / 5` : "—"}
                      </td>
                      <td className="px-4 py-3 text-muted">
                        {survey.comment || "—"}
                      </td>
                      <td className="px-4 py-3 text-right">
                        <a
                          href={`/encuesta/${survey.token}`}
                          target="_blank"
                          rel="noreferrer"
                          className="text-[10px] font-semibold uppercase tracking-[0.12em] text-champagne hover:text-pearl"
                        >
                          Abrir
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </section>

      <section className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <form
          action={createCampaignAction}
          className="space-y-4 rounded-lg border border-white/10 bg-graphite/20 p-6"
        >
          <h2 className="font-display text-2xl font-semibold">Nueva campaña</h2>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Nombre
            </span>
            <input
              name="name"
              type="text"
              required
              maxLength={160}
              placeholder="Reactivación de clientas"
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Segmento
              </span>
              <select
                name="segment"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              >
                {SEGMENTS.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="block">
              <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                Canal
              </span>
              <select
                name="channel"
                className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
              >
                {CHANNELS.map((channel) => (
                  <option key={channel.value} value={channel.value}>
                    {channel.label}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Mensaje
            </span>
            <textarea
              name="message"
              rows={4}
              required
              placeholder="Hola {{nombre}}, te extrañamos..."
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Fecha prevista
            </span>
            <input
              name="scheduled_for"
              type="date"
              defaultValue={addDays(today, 7)}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
              Notas
            </span>
            <textarea
              name="notes"
              rows={2}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60"
            />
          </label>

          <button
            type="submit"
            className="w-full rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
          >
            Guardar campaña
          </button>
        </form>

        <section>
          <div className="mb-4 flex items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-semibold">Campañas</h2>
            <span className="text-[11px] uppercase tracking-[0.12em] text-muted">
              {campaigns.length}
            </span>
          </div>

          {campaigns.length === 0 ? (
            <p className="rounded-lg border border-dashed border-white/15 px-5 py-10 text-center text-sm text-muted">
              Aún no hay campañas planificadas.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[620px] text-left text-sm">
                <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Campaña</th>
                    <th className="px-4 py-3 font-semibold">Segmento</th>
                    <th className="px-4 py-3 font-semibold">Canal</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 font-semibold">Fecha</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {campaigns.map((campaign) => (
                    <tr key={campaign.id} className="align-top">
                      <td className="px-4 py-3">
                        <span className="text-pearl">{campaign.name}</span>
                        <span className="mt-1 block max-w-[260px] truncate text-[11px] text-muted">
                          {campaign.message}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-muted">{campaign.segment_label}</td>
                      <td className="px-4 py-3 text-muted">{campaign.channel_label}</td>
                      <td className="px-4 py-3 text-muted">{campaign.status_label}</td>
                      <td className="whitespace-nowrap px-4 py-3 text-muted">
                        {campaign.scheduled_for
                          ? formatShortDate(campaign.scheduled_for)
                          : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <p className="mt-4 rounded-lg border border-white/10 bg-graphite/20 p-4 text-[11px] leading-relaxed text-muted">
            Las campañas quedan planificadas en borrador. El envío por WhatsApp o correo se
            conecta en la Fase 2.5, cuando estén las credenciales y el opt-in.
          </p>
        </section>
      </section>
    </div>
  );
}
