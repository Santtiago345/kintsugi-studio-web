"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

interface LoginFormProps {
  next?: string;
}

export default function LoginForm({ next }: LoginFormProps) {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      const data = (await response.json().catch(() => null)) as
        | { detail?: string; redirect?: string }
        | null;

      if (!response.ok) {
        setError(data?.detail ?? "No se pudo iniciar sesión.");
        return;
      }

      router.push(next || data?.redirect || "/mi-cuenta");
      router.refresh();
    } catch {
      setError("No se pudo conectar con el servidor. Intenta de nuevo.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div>
        <label
          htmlFor="username"
          className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold"
        >
          Usuario
        </label>
        <input
          id="username"
          name="username"
          type="text"
          autoComplete="username"
          required
          value={username}
          onChange={(event) => setUsername(event.target.value)}
          className="mt-2 w-full rounded-lg border border-white/15 bg-graphite/40 px-4 py-3 text-sm text-pearl outline-none transition-colors focus:border-gold/60"
        />
      </div>

      <div>
        <label
          htmlFor="password"
          className="text-[10px] font-semibold uppercase tracking-[0.2em] text-gold"
        >
          Contraseña
        </label>
        <input
          id="password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          className="mt-2 w-full rounded-lg border border-white/15 bg-graphite/40 px-4 py-3 text-sm text-pearl outline-none transition-colors focus:border-gold/60"
        />
      </div>

      {error && (
        <p
          role="alert"
          className="rounded-lg border border-red-400/30 bg-red-400/10 px-4 py-3 text-sm text-red-200"
        >
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-full bg-gold px-6 py-3 text-[11px] font-semibold uppercase tracking-[0.18em] text-ink transition-transform hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {loading ? "Ingresando…" : "Ingresar"}
      </button>

      <p className="text-center text-xs text-muted">
        ¿Aún no tienes cuenta?{" "}
        <Link href="/reservar" className="text-champagne hover:text-pearl">
          Reserva tu primera cita
        </Link>
      </p>
    </form>
  );
}
