import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import AppointmentActions from "@/components/appointment-actions";
import LogoutButton from "@/components/logout-button";
import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";
import StatusBadge from "@/components/status-badge";
import { displayName, isStaffRole } from "@/lib/auth";
import {
  formatCOP,
  formatLongDate,
  formatTime,
  todayInBogota,
} from "@/lib/format";
import { currentUser, getAccessToken, getAppointments } from "@/lib/server-api";

export const metadata: Metadata = {
  title: "Mi cuenta",
  description: "Tus citas y tu historial en Kintsugi Studio.",
};

export const dynamic = "force-dynamic";

export default async function MiCuentaPage() {
  const user = await currentUser();
  if (!user) {
    redirect("/login?next=/mi-cuenta");
  }
  if (isStaffRole(user.role)) {
    redirect("/admin");
  }

  const access = await getAccessToken();
  if (!access) {
    redirect("/login?next=/mi-cuenta");
  }

  const today = todayInBogota();
  const appointments = await getAppointments(access);

  const upcoming = appointments
    .filter(
      (appointment) =>
        appointment.date >= today &&
        appointment.status !== "cancelled" &&
        appointment.status !== "completed",
    )
    .sort((a, b) =>
      `${a.date}${a.start_time}`.localeCompare(`${b.date}${b.start_time}`),
    );

  const history = appointments
    .filter((appointment) => !upcoming.includes(appointment))
    .sort((a, b) =>
      `${b.date}${b.start_time}`.localeCompare(`${a.date}${a.start_time}`),
    );

  const nextAppointment = upcoming[0];

  return (
    <>
      <SiteHeader />

      <main className="min-h-[70vh] bg-ink text-pearl">
        <section className="gold-glow border-b border-white/10">
          <div className="mx-auto max-w-5xl px-6 py-16">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                  Mi cuenta
                </p>
                <h1 className="mt-3 font-display text-5xl font-semibold">
                  Hola, <em className="italic text-champagne">{displayName(user)}.</em>
                </h1>
                <p className="mt-3 text-sm text-muted">
                  Aquí encuentras tus próximas citas y tu historial en el estudio.
                </p>
              </div>
              <div className="rounded-full border border-white/15 px-4 py-2">
                <LogoutButton />
              </div>
            </div>
          </div>
        </section>

        <div className="mx-auto max-w-5xl space-y-12 px-6 py-12">
          <section>
            <div className="mb-4 flex items-center justify-between gap-4">
              <h2 className="font-display text-2xl font-semibold">Próximas citas</h2>
              <Link
                href="/reservar"
                className="rounded-full bg-gold px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.16em] text-ink"
              >
                Reservar otra
              </Link>
            </div>

            {upcoming.length === 0 ? (
              <div className="rounded-lg border border-dashed border-white/15 px-6 py-10 text-center">
                <p className="text-sm text-muted">
                  No tienes citas próximas. ¿Te animas a reservar tu próximo momento?
                </p>
                <Link
                  href="/reservar"
                  className="mt-4 inline-flex rounded-full border border-gold/40 px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.16em] text-champagne hover:bg-gold/10"
                >
                  Agendar cita
                </Link>
              </div>
            ) : (
              <ul className="space-y-3">
                {upcoming.map((appointment) => {
                  const total = appointment.items.reduce(
                    (sum, item) => sum + item.price,
                    0,
                  );
                  return (
                    <li
                      key={appointment.id}
                      className={`rounded-lg border p-5 ${
                        appointment.id === nextAppointment?.id
                          ? "border-gold/40 bg-gold/5"
                          : "border-white/10 bg-graphite/20"
                      }`}
                    >
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div>
                          {appointment.id === nextAppointment?.id && (
                            <p className="mb-2 text-[10px] font-semibold uppercase tracking-[0.16em] text-gold">
                              Tu próxima cita
                            </p>
                          )}
                          <p className="font-display text-xl text-pearl">
                            {formatLongDate(appointment.date)}
                          </p>
                          <p className="text-sm text-champagne">
                            {formatTime(appointment.start_time)} –{" "}
                            {formatTime(appointment.end_time)}
                          </p>
                        </div>
                        <StatusBadge
                          status={appointment.status}
                          label={appointment.status_label}
                        />
                      </div>
                      <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-3 text-sm">
                        <span className="text-muted">
                          {appointment.items.map((item) => item.service.name).join(", ")}
                        </span>
                        <span className="text-champagne">{formatCOP(total)}</span>
                      </div>
                      <p className="mt-2 text-xs text-muted">
                        Profesional: {appointment.professional}
                      </p>
                      <AppointmentActions
                        appointmentId={appointment.id}
                        professionalId={appointment.professional_id}
                        duration={appointment.duration_min}
                        currentDate={appointment.date}
                        canCancel={appointment.can_cancel}
                        canReschedule={appointment.can_reschedule}
                        rescheduleCount={appointment.reschedule_count}
                      />
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          {history.length > 0 && (
            <section>
              <h2 className="mb-4 font-display text-2xl font-semibold">Historial</h2>
              <ul className="divide-y divide-white/10 rounded-lg border border-white/10">
                {history.map((appointment) => (
                  <li
                    key={appointment.id}
                    className="flex flex-wrap items-center justify-between gap-3 px-5 py-4"
                  >
                    <div>
                      <p className="text-sm text-pearl">
                        {formatLongDate(appointment.date)}
                      </p>
                      <p className="text-xs text-muted">
                        {appointment.items.map((item) => item.service.name).join(", ")}
                      </p>
                    </div>
                    <StatusBadge
                      status={appointment.status}
                      label={appointment.status_label}
                    />
                  </li>
                ))}
              </ul>
            </section>
          )}

          <section className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-white/10 bg-graphite/20 p-6">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-gold">
                ¿Necesitas ayuda?
              </p>
              <p className="mt-1 text-sm text-muted">
                Escríbenos por WhatsApp y te ayudamos a mover o confirmar tu cita.
              </p>
            </div>
            <a
              href="https://wa.me/573132065167"
              className="rounded-full border border-gold/40 px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.16em] text-champagne hover:bg-gold/10"
            >
              Escribir por WhatsApp
            </a>
          </section>
        </div>
      </main>

      <SiteFooter />
    </>
  );
}
