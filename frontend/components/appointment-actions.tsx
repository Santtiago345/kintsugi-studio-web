"use client";

import { useActionState, useEffect, useState } from "react";

import { formatTime } from "@/lib/format";

import {
  cancelAppointmentAction,
  rescheduleAppointmentAction,
  type AppointmentActionState,
} from "@/app/mi-cuenta/actions";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

interface Slot {
  start: string;
  end: string;
}

interface AppointmentActionsProps {
  appointmentId: number;
  professionalId: number;
  duration: number;
  currentDate: string;
  canCancel: boolean;
  canReschedule: boolean;
  rescheduleCount: number;
}

function todayLocal(): string {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 10);
}

export default function AppointmentActions({
  appointmentId,
  professionalId,
  duration,
  currentDate,
  canCancel,
  canReschedule,
  rescheduleCount,
}: AppointmentActionsProps) {
  const today = todayLocal();
  const [open, setOpen] = useState(false);
  const [date, setDate] = useState(currentDate >= today ? currentDate : today);
  const [slots, setSlots] = useState<Slot[]>([]);
  const [loading, setLoading] = useState(false);
  const [fetchError, setFetchError] = useState<string | null>(null);

  const [cancelState, cancelAction, cancelPending] = useActionState<
    AppointmentActionState,
    FormData
  >(cancelAppointmentAction, {});

  const [rescheduleState, rescheduleAction, reschedulePending] = useActionState<
    AppointmentActionState,
    FormData
  >(rescheduleAppointmentAction, {});

  useEffect(() => {
    if (!open) {
      return;
    }

    let active = true;
    setLoading(true);
    setFetchError(null);

    const params = new URLSearchParams({
      professional: String(professionalId),
      date,
      duration: String(duration || 60),
    });

    fetch(`${API_URL}/availability/?${params.toString()}`)
      .then(async (response) => {
        if (!response.ok) {
          throw new Error("availability");
        }
        return (await response.json()) as { slots?: Slot[] };
      })
      .then((data) => {
        if (active) {
          setSlots(data.slots ?? []);
        }
      })
      .catch(() => {
        if (active) {
          setSlots([]);
          setFetchError("No se pudieron cargar los horarios.");
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [open, date, professionalId, duration]);

  return (
    <div className="mt-4 border-t border-white/10 pt-4">
      <div className="flex flex-wrap items-center gap-3">
        <button
          type="button"
          disabled={!canReschedule}
          onClick={() => setOpen((value) => !value)}
          className="rounded-full border border-gold/40 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-champagne transition-colors hover:bg-gold/10 disabled:cursor-not-allowed disabled:opacity-40"
        >
          {open ? "Cerrar reprogramación" : "Reprogramar"}
        </button>

        <form
          action={cancelAction}
          onSubmit={(event) => {
            if (!window.confirm("¿Seguro que quieres cancelar esta cita?")) {
              event.preventDefault();
            }
          }}
        >
          <input type="hidden" name="id" value={appointmentId} />
          <button
            type="submit"
            disabled={cancelPending || !canCancel}
            className="rounded-full border border-white/15 px-4 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted transition-colors hover:border-red-400/40 hover:text-red-200 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {cancelPending ? "Cancelando…" : "Cancelar cita"}
          </button>
        </form>

        {cancelState.error && (
          <p className="text-[11px] text-red-200">{cancelState.error}</p>
        )}
      </div>

      <p className="mt-3 text-[11px] leading-relaxed text-muted">
        {rescheduleCount >= 1
          ? "Esta cita ya fue reprogramada una vez."
          : "Puedes reprogramar o cancelar hasta 12 h antes."}
        {!canCancel
          ? " Está dentro de las 12 h finales y ya no se puede modificar desde el portal."
          : rescheduleCount === 0
            ? " La reprogramación se permite una sola vez."
            : ""}
      </p>

      {open && (
        <form
          action={rescheduleAction}
          className="mt-4 grid gap-3 sm:grid-cols-[1fr_1fr_auto] sm:items-end"
        >
          <input type="hidden" name="id" value={appointmentId} />

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-gold">
              Nueva fecha
            </span>
            <input
              type="date"
              name="date"
              min={today}
              value={date}
              onChange={(event) => setDate(event.target.value)}
              required
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none [color-scheme:dark] focus:border-gold/60"
            />
          </label>

          <label className="block">
            <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-gold">
              Nueva hora
            </span>
            <select
              name="start_time"
              required
              disabled={loading || slots.length === 0}
              className="mt-1 w-full rounded-lg border border-white/15 bg-ink px-3 py-2 text-sm text-pearl outline-none focus:border-gold/60 disabled:opacity-60"
            >
              <option value="">
                {loading
                  ? "Buscando horarios…"
                  : slots.length === 0
                    ? "Sin horarios para esta fecha"
                    : "Elige una hora"}
              </option>
              {slots.map((slot) => (
                <option key={slot.start} value={slot.start}>
                  {formatTime(slot.start)} – {formatTime(slot.end)}
                </option>
              ))}
            </select>
          </label>

          <button
            type="submit"
            disabled={reschedulePending || loading || slots.length === 0}
            className="rounded-full bg-gold px-5 py-2.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink disabled:cursor-not-allowed disabled:opacity-50"
          >
            {reschedulePending ? "Guardando…" : "Confirmar"}
          </button>

          {fetchError && (
            <p className="text-[11px] text-red-200 sm:col-span-3">{fetchError}</p>
          )}
          {rescheduleState.error && (
            <p className="text-[11px] text-red-200 sm:col-span-3">
              {rescheduleState.error}
            </p>
          )}
          {!loading && !fetchError && slots.length === 0 && (
            <p className="text-[11px] text-muted sm:col-span-3">
              Prueba otra fecha: no quedan cupos disponibles para este servicio.
            </p>
          )}
        </form>
      )}
    </div>
  );
}
