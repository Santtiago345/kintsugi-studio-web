"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import BookingSummary from "@/components/booking-summary";
import ServicePicker from "@/components/service-picker";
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
import { totalReservedMinutes } from "@/lib/booking";
import { formatMinutes, isBookableService, priceSummary } from "@/lib/catalog";
import {
  formatCOP,
  formatLongDate,
  formatShortDate,
  formatTime,
  todayInBogota,
} from "@/lib/format";

type Step = 1 | 2 | 3;

const STEP_LABELS = ["Servicio y especialista", "Fecha y hora", "Tus datos"];

const WHATSAPP_URL = "https://wa.me/573132065167";

function StepIndicator({ step }: { step: Step }) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      {STEP_LABELS.map((label, index) => {
        const number = (index + 1) as Step;
        const active = step === number;
        const done = step > number;
        return (
          <div key={label} className="flex items-center gap-2">
            <span
              className={`flex h-6 w-6 items-center justify-center rounded-full border text-[11px] ${
                active
                  ? "border-gold bg-gold text-ink"
                  : done
                    ? "border-gold/40 text-gold"
                    : "border-white/15 text-muted"
              }`}
            >
              {done ? "✓" : number}
            </span>
            <span
              className={`text-[10px] uppercase tracking-[0.14em] ${
                active ? "text-pearl" : "text-muted"
              }`}
            >
              {label}
            </span>
            {index < STEP_LABELS.length - 1 && <span className="h-px w-5 bg-white/15" />}
          </div>
        );
      })}
    </div>
  );
}

type SlotGroupProps = {
  title: string;
  slots: AvailabilitySlot[];
  selectedSlot: string | null;
  onSelect: (slot: string) => void;
};

function SlotGroup({ title, slots, selectedSlot, onSelect }: SlotGroupProps) {
  if (slots.length === 0) {
    return null;
  }

  return (
    <div>
      <p className="mb-2 text-[10px] uppercase tracking-[0.18em] text-muted">{title}</p>
      <div className="grid grid-cols-3 gap-2 sm:grid-cols-5">
        {slots.map((slot) => (
          <button
            key={slot.start}
            type="button"
            onClick={() => onSelect(slot.start)}
            aria-pressed={selectedSlot === slot.start}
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
  );
}

export default function ReservarPage() {
  const [step, setStep] = useState<Step>(1);

  const [categories, setCategories] = useState<ServiceCategory[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [loadingCatalog, setLoadingCatalog] = useState(true);

  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [professionals, setProfessionals] = useState<Professional[]>([]);
  const [loadingProfessionals, setLoadingProfessionals] = useState(false);
  const [professionalsError, setProfessionalsError] = useState<string | null>(null);

  const [professionalId, setProfessionalId] = useState<number | null>(null);
  const [date, setDate] = useState("");
  const [slots, setSlots] = useState<AvailabilitySlot[]>([]);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [slotsError, setSlotsError] = useState<string | null>(null);
  const [selectedSlot, setSelectedSlot] = useState<string | null>(null);

  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [notes, setNotes] = useState("");

  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [appointment, setAppointment] = useState<Appointment | null>(null);

  const bookableServices = useMemo(
    () => services.filter(isBookableService),
    [services],
  );

  const serviceById = useMemo(
    () => new Map(bookableServices.map((service) => [service.id, service])),
    [bookableServices],
  );

  const selectedServices = useMemo(
    () =>
      selectedIds
        .map((id) => serviceById.get(id))
        .filter((service): service is Service => Boolean(service)),
    [selectedIds, serviceById],
  );

  const duration = totalReservedMinutes(selectedServices);
  const hiddenCount = services.length - bookableServices.length;
  const hasContact = phone.trim().length > 0 || email.trim().length > 0;
  const selectedProfessional =
    professionals.find((professional) => professional.id === professionalId) ?? null;

  const upcomingDays = useMemo(() => {
    const [year, month, day] = todayInBogota().split("-").map(Number);
    return Array.from({ length: 7 }, (_, index) => {
      const current = new Date(year, month - 1, day + index, 12);
      const iso = `${current.getFullYear()}-${String(current.getMonth() + 1).padStart(2, "0")}-${String(current.getDate()).padStart(2, "0")}`;
      return { iso, label: formatShortDate(iso) };
    });
  }, []);

  const morningSlots = slots.filter((slot) => slot.start < "12:00");
  const afternoonSlots = slots.filter((slot) => slot.start >= "12:00");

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
        if (active) {
          setError("No se pudo cargar el catálogo. Verifica que la API esté corriendo.");
        }
      } finally {
        if (active) {
          setLoadingCatalog(false);
        }
      }
    }

    load();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (selectedIds.length === 0) {
      setProfessionals([]);
      setLoadingProfessionals(false);
      setProfessionalsError(null);
      return;
    }

    let active = true;
    setLoadingProfessionals(true);
    setProfessionalsError(null);

    Promise.all(selectedIds.map((id) => getServiceProfessionals(id)))
      .then((lists) => {
        if (!active) {
          return;
        }
        const [first = [], ...rest] = lists;
        const common = first.filter((professional) =>
          rest.every((list) =>
            list.some((candidate) => candidate.id === professional.id),
          ),
        );
        setProfessionals(common);
        setProfessionalId((current) =>
          current != null && common.some((professional) => professional.id === current)
            ? current
            : null,
        );
      })
      .catch(() => {
        if (active) {
          setProfessionals([]);
          setProfessionalsError("No se pudieron cargar los especialistas disponibles.");
        }
      })
      .finally(() => {
        if (active) {
          setLoadingProfessionals(false);
        }
      });

    return () => {
      active = false;
    };
  }, [selectedIds]);

  useEffect(() => {
    if (professionalId == null || !date || duration <= 0) {
      setSlots([]);
      setSlotsError(null);
      return;
    }

    let active = true;
    setLoadingSlots(true);
    setSlotsError(null);

    getAvailability(professionalId, date, duration)
      .then((data) => {
        if (active) {
          setSlots(data.slots);
        }
      })
      .catch(() => {
        if (active) {
          setSlots([]);
          setSlotsError("No se pudieron cargar los horarios disponibles.");
        }
      })
      .finally(() => {
        if (active) {
          setLoadingSlots(false);
        }
      });

    return () => {
      active = false;
    };
  }, [professionalId, date, duration]);

  function resetAfterServiceChange() {
    setProfessionalId(null);
    setDate("");
    setSelectedSlot(null);
    setSlots([]);
    setSlotsError(null);
  }

  function toggleService(service: Service) {
    setSelectedIds((current) =>
      current.includes(service.id)
        ? current.filter((id) => id !== service.id)
        : [...current, service.id],
    );
    setError(null);
    resetAfterServiceChange();
  }

  function clearServices() {
    setSelectedIds([]);
    setError(null);
    resetAfterServiceChange();
  }

  async function confirm() {
    if (
      selectedServices.length === 0 ||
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
        services: selectedIds,
        date,
        start_time: selectedSlot,
        client_name: name.trim(),
        client_phone: phone.trim(),
        client_email: email.trim(),
        notes: notes.trim(),
      });
      setAppointment(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo reservar la cita.");
    } finally {
      setSubmitting(false);
    }
  }

  if (appointment) {
    const appointmentMinutes =
      appointment.duration_min ??
      appointment.items.reduce((sum, item) => sum + (item.duration_min ?? 0), 0);
    const appointmentTotal = appointment.items.reduce((sum, item) => sum + item.price, 0);
    const whatsappText = encodeURIComponent(
      `Hola, acabo de reservar una cita en Kintsugi Studio para el ${formatLongDate(
        appointment.date,
      )} a las ${formatTime(appointment.start_time)}. Servicios: ${appointment.items
        .map((item) => item.service.name)
        .join(", ")}.`,
    );

    return (
      <>
        <SiteHeader />
        <main className="min-h-screen bg-ink px-6 py-16 text-pearl">
          <div className="mx-auto max-w-2xl rounded-2xl border border-gold/25 bg-graphite/30 p-6 sm:p-8">
            <p className="text-[11px] uppercase tracking-[0.3em] text-gold">Reserva enviada</p>
            <h1 className="mt-4 font-display text-4xl">¡Gracias, {appointment.client_name}!</h1>
            <p className="mt-4 text-sm text-muted">
              Tu cita quedó registrada con estado{" "}
              <span className="text-champagne">{appointment.status_label}</span>. El salón la
              confirmará por WhatsApp o correo.
            </p>

            <div className="mt-6 rounded-xl border border-white/10 bg-ink/40 p-4">
              <p className="text-[10px] uppercase tracking-[0.2em] text-gold">Servicios</p>
              <ul className="mt-3 space-y-2">
                {appointment.items.map((item) => (
                  <li key={item.id} className="flex items-start justify-between gap-3 text-sm">
                    <span>
                      {item.service.name}
                      <span className="ml-2 text-xs text-muted">
                        {item.duration_min != null ? `${item.duration_min} min` : ""}
                      </span>
                    </span>
                    <span className="text-champagne">{formatCOP(item.price)}</span>
                  </li>
                ))}
              </ul>
              <div className="mt-3 flex items-center justify-between border-t border-white/10 pt-3 text-sm">
                <span className="text-muted">Total estimado</span>
                <span className="text-champagne">{formatCOP(appointmentTotal)}</span>
              </div>
            </div>

            <dl className="mt-5 space-y-2 text-sm">
              <div className="flex justify-between gap-4">
                <dt className="text-muted">Especialista</dt>
                <dd>{appointment.professional}</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted">Fecha</dt>
                <dd>{formatLongDate(appointment.date)}</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted">Hora</dt>
                <dd>
                  {formatTime(appointment.start_time)} – {formatTime(appointment.end_time)}
                </dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted">Duración</dt>
                <dd>{formatMinutes(appointmentMinutes)}</dd>
              </div>
            </dl>

            <div className="mt-6 flex flex-col gap-2 sm:flex-row">
              <a
                href={`${WHATSAPP_URL}?text=${whatsappText}`}
                target="_blank"
                rel="noreferrer"
                className="inline-flex flex-1 items-center justify-center rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink"
              >
                Escribir por WhatsApp
              </a>
              <Link
                href="/"
                className="inline-flex flex-1 items-center justify-center rounded-full border border-white/20 px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-champagne"
              >
                Volver al inicio
              </Link>
            </div>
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
        <section className="border-b border-white/10 px-6 py-10 sm:py-12">
          <div className="mx-auto max-w-6xl">
            <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
              <div>
                <p className="text-[11px] font-semibold uppercase tracking-[0.3em] text-gold">
                  Reserva
                </p>
                <h1 className="mt-3 font-display text-4xl sm:text-5xl">Reserva tu cita</h1>
                <p className="mt-3 max-w-xl text-sm leading-relaxed text-muted">
                  Combina varios servicios en una sola cita. Elige a tu especialista y te
                  mostramos la disponibilidad real del salón.
                </p>
              </div>
              <StepIndicator step={step} />
            </div>
          </div>
        </section>

        <div className="mx-auto max-w-6xl px-6 py-10 pb-28 lg:pb-10">
          {error && (
            <p className="mb-6 rounded-lg border border-red-900/50 bg-red-950/30 px-4 py-3 text-sm text-red-200">
              {error}
            </p>
          )}

          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_340px]">
            <div className="min-w-0">
              {step === 1 && (
                <div className="space-y-6">
                  <section className="rounded-2xl border border-white/10 bg-graphite/20 p-5 sm:p-6">
                    <div className="flex flex-wrap items-baseline justify-between gap-3">
                      <div>
                        <h2 className="font-display text-2xl text-champagne">
                          ¿Qué te vas a hacer?
                        </h2>
                        <p className="mt-1 text-sm text-muted">
                          Puedes elegir varios servicios; la duración y el valor se suman
                          automáticamente.
                        </p>
                      </div>
                      <span className="text-[10px] uppercase tracking-[0.16em] text-muted">
                        {bookableServices.length} reservables
                      </span>
                    </div>

                    {loadingCatalog ? (
                      <p className="mt-5 text-sm text-muted">Cargando catálogo…</p>
                    ) : bookableServices.length === 0 ? (
                      <p className="mt-5 text-sm text-muted">
                        No hay servicios reservables en línea por ahora. Escríbenos por WhatsApp
                        para agendar una valoración.
                      </p>
                    ) : (
                      <>
                        {hiddenCount > 0 && (
                          <p className="mt-3 text-xs text-muted">
                            Los adicionales y las promociones sin duración se cotizan en el
                            salón; no aparecen en este paso.
                          </p>
                        )}
                        <div className="mt-5">
                          <ServicePicker
                            services={bookableServices}
                            categories={categories}
                            selected={selectedServices}
                            onToggle={toggleService}
                            onClear={clearServices}
                          />
                        </div>
                      </>
                    )}
                  </section>

                  <section className="rounded-2xl border border-white/10 bg-graphite/20 p-5 sm:p-6">
                    <div className="flex flex-wrap items-baseline justify-between gap-3">
                      <div>
                        <h2 className="font-display text-2xl text-champagne">¿Con quién?</h2>
                        <p className="mt-1 text-sm text-muted">
                          Mostramos solo especialistas que realizan todos los servicios
                          seleccionados.
                        </p>
                      </div>
                      <span className="text-[10px] uppercase tracking-[0.16em] text-muted">
                        Paso 1
                      </span>
                    </div>

                    {selectedServices.length === 0 ? (
                      <p className="mt-5 text-sm text-muted">
                        Elige al menos un servicio para ver las especialistas disponibles.
                      </p>
                    ) : loadingProfessionals ? (
                      <p className="mt-5 text-sm text-muted">Cargando especialistas…</p>
                    ) : professionalsError ? (
                      <p className="mt-5 rounded-xl border border-red-900/40 bg-red-950/20 px-4 py-3 text-sm text-red-200">
                        {professionalsError}
                      </p>
                    ) : professionals.length === 0 ? (
                      <div className="mt-5 rounded-xl border border-amber-400/30 bg-amber-400/10 p-4 text-sm text-amber-100">
                        <p className="font-medium">
                          No hay una especialista que realice todos los servicios juntos.
                        </p>
                        <p className="mt-1 text-xs leading-relaxed text-amber-100/80">
                          Quita un servicio o escríbenos para organizar la cita en dos momentos.
                        </p>
                        <a
                          href={WHATSAPP_URL}
                          target="_blank"
                          rel="noreferrer"
                          className="mt-3 inline-flex text-[11px] font-semibold uppercase tracking-[0.14em] text-champagne underline underline-offset-4"
                        >
                          Hablar con una asesora
                        </a>
                      </div>
                    ) : (
                      <div className="mt-5 grid gap-2 sm:grid-cols-2">
                        {professionals.map((professional) => (
                          <button
                            key={professional.id}
                            type="button"
                            aria-pressed={professionalId === professional.id}
                            onClick={() => {
                              setProfessionalId(professional.id);
                              setSelectedSlot(null);
                            }}
                            className={`flex items-center gap-3 rounded-xl border px-4 py-3 text-left transition ${
                              professionalId === professional.id
                                ? "border-gold bg-gold/10"
                                : "border-white/10 hover:border-white/30"
                            }`}
                          >
                            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-gold/30 bg-gold/10 font-display text-lg text-champagne">
                              {professional.name.slice(0, 1)}
                            </span>
                            <span className="min-w-0">
                              <span className="block truncate text-sm">{professional.name}</span>
                              {professional.role && (
                                <span className="block truncate text-xs text-muted">
                                  {professional.role}
                                </span>
                              )}
                            </span>
                          </button>
                        ))}
                      </div>
                    )}
                  </section>
                </div>
              )}

              {step === 2 && (
                <section className="rounded-2xl border border-white/10 bg-graphite/20 p-5 sm:p-6">
                  <div className="flex flex-wrap items-baseline justify-between gap-3">
                    <div>
                      <h2 className="font-display text-2xl text-champagne">Fecha y hora</h2>
                      <p className="mt-1 text-sm text-muted">
                        La disponibilidad ya contempla la duración total de tus servicios.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setStep(1)}
                      className="text-[10px] uppercase tracking-[0.14em] text-muted transition hover:text-pearl"
                    >
                      Cambiar servicios
                    </button>
                  </div>

                  <div className="mt-5">
                    <p className="text-[10px] uppercase tracking-[0.18em] text-muted">
                      Próximos días
                    </p>
                    <div className="mt-2 flex gap-2 overflow-x-auto pb-1 [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden sm:flex-wrap sm:overflow-visible sm:pb-0">
                      {upcomingDays.map((day) => (
                        <button
                          key={day.iso}
                          type="button"
                          onClick={() => {
                            setDate(day.iso);
                            setSelectedSlot(null);
                          }}
                          aria-pressed={date === day.iso}
                          className={`shrink-0 rounded-lg border px-3 py-2 text-xs capitalize transition ${
                            date === day.iso
                              ? "border-gold bg-gold/20 text-champagne"
                              : "border-white/15 text-muted hover:border-white/30 hover:text-pearl"
                          }`}
                        >
                          {day.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  <label className="mt-4 block text-sm text-muted">
                    Otra fecha
                    <input
                      type="date"
                      min={todayInBogota()}
                      value={date}
                      onChange={(event) => {
                        setDate(event.target.value);
                        setSelectedSlot(null);
                      }}
                      className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                    />
                  </label>

                  {loadingSlots ? (
                    <p className="mt-6 text-sm text-muted">Cargando horarios…</p>
                  ) : slotsError ? (
                    <p className="mt-6 rounded-lg border border-red-900/40 bg-red-950/20 px-4 py-3 text-sm text-red-200">
                      {slotsError}
                    </p>
                  ) : slots.length === 0 ? (
                    <p className="mt-6 text-sm text-muted">
                      {date
                        ? "No hay horarios disponibles para esa fecha. Prueba otro día."
                        : "Selecciona una fecha para ver los horarios."}
                    </p>
                  ) : (
                    <div className="mt-6 space-y-5">
                      <SlotGroup
                        title="Mañana"
                        slots={morningSlots}
                        selectedSlot={selectedSlot}
                        onSelect={setSelectedSlot}
                      />
                      <SlotGroup
                        title="Tarde"
                        slots={afternoonSlots}
                        selectedSlot={selectedSlot}
                        onSelect={setSelectedSlot}
                      />
                    </div>
                  )}
                </section>
              )}

              {step === 3 && (
                <section className="rounded-2xl border border-white/10 bg-graphite/20 p-5 sm:p-6">
                  <div className="flex flex-wrap items-baseline justify-between gap-3">
                    <div>
                      <h2 className="font-display text-2xl text-champagne">Tus datos</h2>
                      <p className="mt-1 text-sm text-muted">
                        Con esto asociamos la cita a tu historial y el salón puede contactarte.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setStep(2)}
                      className="text-[10px] uppercase tracking-[0.14em] text-muted transition hover:text-pearl"
                    >
                      Cambiar fecha
                    </button>
                  </div>

                  <div className="mt-5 grid gap-4 sm:grid-cols-2">
                    <label className="block text-sm text-muted sm:col-span-2">
                      Nombre completo *
                      <input
                        value={name}
                        onChange={(event) => setName(event.target.value)}
                        autoComplete="name"
                        className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                      />
                    </label>
                    <label className="block text-sm text-muted">
                      Teléfono (WhatsApp)
                      <input
                        type="tel"
                        inputMode="tel"
                        value={phone}
                        onChange={(event) => setPhone(event.target.value)}
                        autoComplete="tel"
                        className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                      />
                    </label>
                    <label className="block text-sm text-muted">
                      Correo
                      <input
                        type="email"
                        value={email}
                        onChange={(event) => setEmail(event.target.value)}
                        autoComplete="email"
                        className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl"
                      />
                    </label>
                    <label className="block text-sm text-muted sm:col-span-2">
                      Notas para la especialista (opcional)
                      <textarea
                        value={notes}
                        onChange={(event) => setNotes(event.target.value)}
                        rows={3}
                        placeholder="Alergias, preferencias o algo que debamos saber."
                        className="mt-1 block w-full rounded-lg border border-white/20 bg-graphite px-3 py-2 text-pearl placeholder:text-muted/60"
                      />
                    </label>
                  </div>
                  <p className="mt-2 text-xs text-muted">
                    Deja al menos un teléfono o correo para asociar la cita a tu historial.
                  </p>

                  <div className="mt-6 rounded-xl border border-white/10 bg-ink/40 p-4">
                    <h3 className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold">
                      Antes de confirmar
                    </h3>
                    <ul className="mt-3 grid gap-2 text-xs leading-relaxed text-muted sm:grid-cols-2">
                      <li>Reprogramación hasta 12 h antes.</li>
                      <li>Tolerancia de 5 min; garantía de 5 días.</li>
                      <li>El abono no es reembolsable.</li>
                      <li>Una sola reprogramación por cita.</li>
                      <li>No se permiten mascotas.</li>
                      <li>Menores de 7 años no pueden ingresar al servicio.</li>
                      <li>El valor final puede variar según la valoración.</li>
                    </ul>
                    <p className="mt-3 text-[11px] text-muted">
                      Al confirmar, aceptas estas políticas de reserva.
                    </p>
                  </div>
                </section>
              )}
            </div>

            <div className="lg:sticky lg:top-24 lg:h-fit">
              <BookingSummary
                services={selectedServices}
                professional={selectedProfessional}
                date={date}
                slot={selectedSlot}
              >
                {step === 1 && (
                  <button
                    type="button"
                    disabled={
                      selectedServices.length === 0 ||
                      professionalId == null ||
                      duration <= 0
                    }
                    onClick={() => setStep(2)}
                    className="w-full rounded-full bg-gold px-5 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Elegir fecha y hora
                  </button>
                )}
                {step === 2 && (
                  <button
                    type="button"
                    disabled={!selectedSlot}
                    onClick={() => setStep(3)}
                    className="w-full rounded-full bg-gold px-5 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Continuar con mis datos
                  </button>
                )}
                {step === 3 && (
                  <button
                    type="button"
                    disabled={!name.trim() || !hasContact || submitting}
                    onClick={confirm}
                    className="w-full rounded-full bg-gold px-5 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    {submitting ? "Reservando…" : "Confirmar reserva"}
                  </button>
                )}

                {step === 1 && selectedServices.length > 0 && professionalId == null && (
                  <p className="text-center text-[11px] text-muted">
                    Elige una especialista para continuar.
                  </p>
                )}
                {step === 2 && !selectedSlot && (
                  <p className="text-center text-[11px] text-muted">
                    Elige un horario para continuar.
                  </p>
                )}
                {step === 3 && (!name.trim() || !hasContact) && (
                  <p className="text-center text-[11px] text-muted">
                    Completa tu nombre y un medio de contacto.
                  </p>
                )}
              </BookingSummary>
            </div>
          </div>
        </div>

        <div className="fixed inset-x-0 bottom-0 z-40 border-t border-white/10 bg-ink/95 px-4 py-3 backdrop-blur lg:hidden">
          <div className="mx-auto flex max-w-6xl items-center gap-3">
            <div className="min-w-0 flex-1">
              <p className="text-[10px] uppercase tracking-[0.14em] text-muted">
                {selectedServices.length}{" "}
                {selectedServices.length === 1 ? "servicio" : "servicios"} ·{" "}
                {formatMinutes(duration)}
              </p>
              <p className="truncate text-sm text-champagne">
                {priceSummary(selectedServices)}
              </p>
            </div>
            {step === 1 && (
              <button
                type="button"
                disabled={
                  selectedServices.length === 0 || professionalId == null || duration <= 0
                }
                onClick={() => setStep(2)}
                className="shrink-0 rounded-full bg-gold px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink disabled:cursor-not-allowed disabled:opacity-40"
              >
                Elegir fecha
              </button>
            )}
            {step === 2 && (
              <button
                type="button"
                disabled={!selectedSlot}
                onClick={() => setStep(3)}
                className="shrink-0 rounded-full bg-gold px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink disabled:cursor-not-allowed disabled:opacity-40"
              >
                Continuar
              </button>
            )}
            {step === 3 && (
              <button
                type="button"
                disabled={!name.trim() || !hasContact || submitting}
                onClick={confirm}
                className="shrink-0 rounded-full bg-gold px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink disabled:cursor-not-allowed disabled:opacity-40"
              >
                {submitting ? "Reservando…" : "Confirmar"}
              </button>
            )}
          </div>
        </div>
      </main>
      <SiteFooter />
    </>
  );
}
