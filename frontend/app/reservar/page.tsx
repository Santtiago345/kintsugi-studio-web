"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import SiteFooter from "@/components/site-footer";
import SiteHeader from "@/components/site-header";
import {
  createAppointment,
  getAvailability,
  getCategories,
  getServiceProfessionals,
  getServices,
  type Appointment,
  type AvailabilitySlot,
  type Professional,
  type Service,
  type ServiceCategory,
} from "@/lib/api";
import { reservedMinutes } from "@/lib/booking";
import {
  groupServicesByCategory,
  isBookableService,
  priceLabel,
  type ServiceGroup,
} from "@/lib/catalog";

type Step = 1 | 2 | 3 | 4 | 5;

const todayString = () => {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
};

export default function ReservarPage() {
  const [step, setStep] = useState<Step>(1);

  const [categories, setCategories] = useState<ServiceCategory[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [loadingCatalog, setLoadingCatalog] = useState(true);

  const [serviceId, setServiceId] = useState<number | null>(null);
  const [professionals, setProfessionals] = useState<Professional[]>([]);
  const [loadingProfessionals, setLoadingProfessionals] = useState(false);

  const [professionalId, setProfessionalId] = useState<number | null>(null);
  const [date, setDate] = useState<string>("");
  const [slots, setSlots] = useState<AvailabilitySlot[]>([]);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [selectedSlot, setSelectedSlot] = useState<string | null>(null);

  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");

  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [appointment, setAppointment] = useState<Appointment | null>(null);

  const bookableServices = useMemo(
    () => services.filter(isBookableService),
    [services],
  );

  const groups: ServiceGroup[] = useMemo(
    () => groupServicesByCategory(bookableServices, categories),
    [bookableServices, categories],
  );

  const hiddenCount = services.length - bookableServices.length;
  const hasContact = phone.trim().length > 0 || email.trim().length > 0;

  const selectedService =
    bookableServices.find((service) => service.id === serviceId) ?? null;
  const duration = selectedService ? reservedMinutes(selectedService) : 0;

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [cats, svcs] = await Promise.all([getCategories(), getServices()]);
        if (active) {
          setCategories(cats);
          setServices(svcs);
        }
      } catch {
        if (active) setError("No se pudo cargar el catálogo. Verifica que la API esté corriendo.");
      } finally {
        if (active) setLoadingCatalog(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (serviceId == null) return;
    let active = true;
    setLoadingProfessionals(true);
    getServiceProfessionals(serviceId)
      .then((data) => {
        if (active) setProfessionals(data);
      })
      .catch(() => {
        if (active) setError("No se pudo cargar los profesionales disponibles.");
      })
      .finally(() => {
        if (active) setLoadingProfessionals(false);
      });
    return () => {
      active = false;
    };
  }, [serviceId]);

  useEffect(() => {
    if (professionalId == null || !date || duration <= 0) {
      setSlots([]);
      return;
    }
    let active = true;
    setLoadingSlots(true);
    getAvailability(professionalId, date, duration)
      .then((data) => {
        if (active) setSlots(data.slots);
      })
      .catch(() => {
        if (active) setError("No se pudieron cargar los horarios disponibles.");
      })
      .finally(() => {
        if (active) setLoadingSlots(false);
      });
    return () => {
      active = false;
    };
  }, [professionalId, date, duration]);

  async function confirm() {
    if (
      !selectedService ||
      professionalId == null ||
      !selectedSlot ||
      !name.trim() ||
      !hasContact
    ) {
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      const created = await createAppointment({
        professional: professionalId,
        services: [selectedService.id],
        date,
        start_time: selectedSlot,
        client_name: name.trim(),
        client_phone: phone.trim(),
        client_email: email.trim(),
      });
      setAppointment(created);
      setStep(5);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo reservar la cita.");
    } finally {
      setSubmitting(false);
    }
  }

  if (appointment) {
    return (
      <>
        <SiteHeader />
        <main className="min-h-screen bg-ink px-6 py-16 text-pearl">
        <div className="mx-auto max-w-xl rounded-lg border border-white/10 p-8 text-center">
          <p className="text-[11px] uppercase tracking-[0.3em] text-gold">Reserva enviada</p>
          <h1 className="mt-4 font-display text-4xl">¡Gracias, {appointment.client_name}!</h1>
          <p className="mt-4 text-sm text-muted">
            Tu cita quedó registrada con estado{" "}
            <span className="text-champagne">{appointment.status_label}</span>. El salón la
            confirmará por WhatsApp o correo.
          </p>
          <dl className="mt-8 space-y-2 text-left text-sm">
            <div className="flex justify-between gap-4">
              <dt className="text-muted">Profesional</dt>
              <dd>{appointment.professional}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt className="text-muted">Fecha</dt>
              <dd>{appointment.date}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt className="text-muted">Hora</dt>
              <dd>
                {appointment.start_time.slice(0, 5)} – {appointment.end_time.slice(0, 5)}
              </dd>
            </div>
          </dl>
          <Link
            href="/"
            className="mt-8 inline-block rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
          >
            Volver al inicio
          </Link>
        </div>
        </main>
        <SiteFooter />
      </>
    );
  }

  return (
    <>
      <SiteHeader />
      <main className="min-h-screen bg-ink text-pearl">
        <section className="border-b border-white/10 px-6 py-12">
          <div className="mx-auto max-w-3xl">
            <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
              Reserva
            </p>
            <h1 className="mt-3 font-display text-5xl font-semibold">Reservar mi cita</h1>
            <p className="mt-3 text-sm text-muted">
              Paso {step} de 4 · servicio → profesional → fecha y hora → tus datos.
            </p>
          </div>
        </section>

        <div className="mx-auto max-w-3xl px-6 py-10">
        {error && (
          <p className="mb-6 rounded-lg border border-red-900/50 bg-red-950/30 px-4 py-3 text-sm text-red-200">
            {error}
          </p>
        )}

        {step === 1 && (
          <section>
            {loadingCatalog ? (
              <p className="text-muted">Cargando catálogo…</p>
            ) : groups.length === 0 ? (
              <p className="text-muted">
                No hay servicios reservables en línea por ahora. Escríbenos por WhatsApp para
                agendar una valoración.
              </p>
            ) : (
              <div className="space-y-6">
                {hiddenCount > 0 && (
                  <p className="text-xs text-muted">
                    Los adicionales y las promociones sin duración se cotizan en el salón; no
                    aparecen en este paso.
                  </p>
                )}
                {groups.map((group) => (
                  <fieldset key={group.slug}>
                    <legend className="mb-3 font-display text-2xl text-champagne">
                      {group.name}
                    </legend>
                    <div className="grid gap-2">
                      {group.services.map((service) => (
                        <label
                          key={service.id}
                          className={`flex cursor-pointer items-center justify-between gap-4 rounded-lg border px-4 py-3 transition ${
                            serviceId === service.id
                              ? "border-gold bg-gold/10"
                              : "border-white/10 hover:border-white/30"
                          }`}
                        >
                          <span className="flex items-center gap-3">
                            <input
                              type="radio"
                              name="service"
                              className="accent-gold"
                              checked={serviceId === service.id}
                              onChange={() => setServiceId(service.id)}
                            />
                            <span className="text-sm">{service.name}</span>
                          </span>
                          <span className="whitespace-nowrap text-sm text-champagne">
                            {priceLabel(service)}
                          </span>
                        </label>
                      ))}
                    </div>
                  </fieldset>
                ))}
                <button
                  type="button"
                  disabled={serviceId == null}
                  onClick={() => setStep(2)}
                  className="rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink disabled:opacity-40"
                >
                  Continuar
                </button>
              </div>
            )}
          </section>
        )}

        {step === 2 && (
          <section>
            <h2 className="font-display text-2xl text-champagne">Elige profesional</h2>
            {loadingProfessionals ? (
              <p className="mt-4 text-muted">Cargando profesionales…</p>
            ) : professionals.length === 0 ? (
              <p className="mt-4 text-muted">Este servicio aún no tiene profesionales asignados.</p>
            ) : (
              <div className="mt-4 grid gap-2">
                {professionals.map((professional) => (
                  <label
                    key={professional.id}
                    className={`flex cursor-pointer items-center gap-3 rounded-lg border px-4 py-3 transition ${
                      professionalId === professional.id
                        ? "border-gold bg-gold/10"
                        : "border-white/10 hover:border-white/30"
                    }`}
                  >
                    <input
                      type="radio"
                      name="professional"
                      className="accent-gold"
                      checked={professionalId === professional.id}
                      onChange={() => setProfessionalId(professional.id)}
                    />
                    <span className="text-sm">{professional.name}</span>
                    {professional.role && <span className="text-xs text-muted">· {professional.role}</span>}
                  </label>
                ))}
              </div>
            )}
            <div className="mt-6 flex gap-3">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="rounded-full border border-white/20 px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
              >
                Atrás
              </button>
              <button
                type="button"
                disabled={professionalId == null}
                onClick={() => setStep(3)}
                className="rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink disabled:opacity-40"
              >
                Continuar
              </button>
            </div>
          </section>
        )}

        {step === 3 && (
          <section>
            <h2 className="font-display text-2xl text-champagne">Fecha y hora</h2>
            <label className="mt-4 block text-sm text-muted">
              Fecha
              <input
                type="date"
                min={todayString()}
                value={date}
                onChange={(event) => {
                  setDate(event.target.value);
                  setSelectedSlot(null);
                }}
                className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
              />
            </label>

            {loadingSlots ? (
              <p className="mt-6 text-muted">Cargando horarios…</p>
            ) : slots.length === 0 ? (
              <p className="mt-6 text-muted">
                {date ? "No hay horarios disponibles para esa fecha." : "Selecciona una fecha."}
              </p>
            ) : (
              <div className="mt-6">
                <p className="mb-2 text-xs text-muted">
                  Duración reservada: {duration} min
                </p>
                <div className="grid grid-cols-4 gap-2 sm:grid-cols-6">
                  {slots.map((slot) => (
                    <button
                      key={slot.start}
                      type="button"
                      onClick={() => setSelectedSlot(slot.start)}
                      className={`rounded-lg border px-2 py-2 text-xs transition ${
                        selectedSlot === slot.start
                          ? "border-gold bg-gold/20 text-champagne"
                          : "border-white/15 text-pearl hover:border-white/40"
                      }`}
                    >
                      {slot.start}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="mt-6 flex gap-3">
              <button
                type="button"
                onClick={() => setStep(2)}
                className="rounded-full border border-white/20 px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
              >
                Atrás
              </button>
              <button
                type="button"
                disabled={!selectedSlot}
                onClick={() => setStep(4)}
                className="rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink disabled:opacity-40"
              >
                Continuar
              </button>
            </div>
          </section>
        )}

        {step === 4 && (
          <section>
            <h2 className="font-display text-2xl text-champagne">Tus datos</h2>
            <div className="mt-4 space-y-4">
              <label className="block text-sm text-muted">
                Nombre completo *
                <input
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                />
              </label>
              <label className="block text-sm text-muted">
                Teléfono (WhatsApp)
                <input
                  value={phone}
                  onChange={(event) => setPhone(event.target.value)}
                  className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                />
              </label>
              <label className="block text-sm text-muted">
                Correo
                <input
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                />
              </label>
              <p className="-mt-2 text-xs text-muted">
                Deja al menos un teléfono o correo para asociar la cita a tu historial.
              </p>

              <div className="rounded-lg border border-white/10 bg-graphite/40 px-4 py-3 text-sm">
                <p className="text-muted">Resumen</p>
                <p className="mt-1 text-pearl">{selectedService?.name}</p>
                <p className="text-xs text-muted">
                  {date} · {selectedSlot} · {duration} min
                </p>
              </div>

              <div className="flex gap-3">
                <button
                  type="button"
                  onClick={() => setStep(3)}
                  className="rounded-full border border-white/20 px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
                >
                  Atrás
                </button>
                <button
                  type="button"
                  disabled={!name.trim() || !hasContact || submitting}
                  onClick={confirm}
                  className="rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink disabled:opacity-40"
                >
                  {submitting ? "Reservando…" : "Confirmar reserva"}
                </button>
              </div>
            </div>
          </section>
        )}
        </div>
      </main>
      <SiteFooter />
    </>
  );
}
