export type Role = "Operario" | "Administrador" | "Profesional" | "Cliente" | null;

export interface AuthUser {
  id: number;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
  role: Role;
  is_staff: boolean;
  is_superuser: boolean;
  professional_id: number | null;
  client_id: number | null;
}

export function isStaffRole(role: Role): boolean {
  return role === "Operario" || role === "Administrador";
}

export function roleHome(role: Role): string {
  return isStaffRole(role) ? "/admin" : "/mi-cuenta";
}

export function displayName(user: AuthUser): string {
  const full = [user.first_name, user.last_name].filter(Boolean).join(" ").trim();
  return full || user.username;
}
