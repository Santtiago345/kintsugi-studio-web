"use client";

import { useState, useTransition } from "react";

import { STATUS_STYLES } from "@/lib/format";

const OPTIONS = [
  { value: "pending", label: "Pendiente" },
  { value: "confirmed", label: "Confirmada" },
  { value: "completed", label: "Completada" },
  { value: "cancelled", label: "Cancelada" },
  { value: "no_show", label: "No asistió" },
];

export default function StatusSelect({
  id,
  status,
  action,
}: {
  id: number;
  status: string;
  action: (formData: FormData) => Promise<void>;
}) {
  const [current, setCurrent] = useState(status);
  const [pending, startTransition] = useTransition();

  function handleChange(next: string) {
    setCurrent(next);
    const formData = new FormData();
    formData.set("id", String(id));
    formData.set("status", next);
    startTransition(() => action(formData));
  }

  return (
    <select
      value={current}
      disabled={pending}
      onChange={(event) => handleChange(event.target.value)}
      className={`rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.08em] outline-none disabled:opacity-60 ${
        STATUS_STYLES[current] ?? "border-white/15 bg-white/5 text-muted"
      }`}
    >
      {OPTIONS.map((option) => (
        <option key={option.value} value={option.value} className="bg-ink text-pearl">
          {option.label}
        </option>
      ))}
    </select>
  );
}
