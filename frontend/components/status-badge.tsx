import { STATUS_STYLES } from "@/lib/format";

export default function StatusBadge({
  status,
  label,
}: {
  status: string;
  label: string;
}) {
  return (
    <span
      className={`inline-flex whitespace-nowrap rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.1em] ${
        STATUS_STYLES[status] ?? "border-white/15 bg-white/5 text-muted"
      }`}
    >
      {label}
    </span>
  );
}
