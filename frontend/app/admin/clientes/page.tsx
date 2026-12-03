import Link from "next/link";

import { requireStaff } from "@/lib/admin-session";
import { getClients } from "@/lib/server-api";

export const dynamic = "force-dynamic";

export default async function ClientesPage() {
  const { access } = await requireStaff();
  const clients = await getClients(access);

  return (
    <div className="space-y-8">
      <header>
        <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-gold">
          CRM
        </p>
        <h1 className="mt-2 font-display text-4xl font-semibold">Clientes</h1>
        <p className="mt-1 text-sm text-muted">
          {clients.length} {clients.length === 1 ? "ficha registrada" : "fichas registradas"}
        </p>
      </header>

      {clients.length === 0 ? (
        <p className="rounded-lg border border-dashed border-white/15 px-5 py-12 text-center text-sm text-muted">
          Aún no hay fichas de clientes. Se crean al agendar o desde el admin de Django.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-white/10">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead className="bg-white/5 text-[10px] uppercase tracking-[0.12em] text-muted">
              <tr>
                <th className="px-4 py-3 font-semibold">Nombre</th>
                <th className="px-4 py-3 font-semibold">Teléfono</th>
                <th className="px-4 py-3 font-semibold">Correo</th>
                <th className="px-4 py-3 font-semibold">Documento</th>
                <th className="px-4 py-3 font-semibold">Estado</th>
                <th className="px-4 py-3 text-right font-semibold">Ficha</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/10">
              {clients.map((client) => (
                <tr key={client.id}>
                  <td className="px-4 py-3 font-medium text-pearl">
                    <Link
                      href={`/admin/clientes/${client.id}`}
                      className="hover:text-champagne"
                    >
                      {client.name}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-muted">{client.phone || "—"}</td>
                  <td className="px-4 py-3 text-muted">{client.email || "—"}</td>
                  <td className="px-4 py-3 text-muted">{client.document || "—"}</td>
                  <td className="px-4 py-3">
                    <span
                      className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.1em] ${
                        client.is_active
                          ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-200"
                          : "border-white/15 bg-white/5 text-muted"
                      }`}
                    >
                      {client.is_active ? "Activa" : "Inactiva"}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Link
                      href={`/admin/clientes/${client.id}`}
                      className="text-[10px] font-semibold uppercase tracking-[0.12em] text-champagne hover:text-pearl"
                    >
                      Ver ficha →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
