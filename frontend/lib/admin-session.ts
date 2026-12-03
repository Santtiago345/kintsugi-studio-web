import { redirect } from "next/navigation";

import type { AuthUser } from "./auth";
import { isStaffRole } from "./auth";
import { currentUser, getAccessToken } from "./server-api";

/**
 * Guard para páginas del panel interno. Layout y página se renderizan en
 * paralelo, así que cada página valida el rol antes de pedir datos de staff.
 */
export async function requireStaff(): Promise<{
  user: AuthUser;
  access: string;
}> {
  const user = await currentUser();

  if (!user) {
    redirect("/login?next=/admin");
  }
  if (!isStaffRole(user.role)) {
    redirect(user.role === "Cliente" ? "/mi-cuenta" : "/");
  }

  const access = await getAccessToken();
  if (!access) {
    redirect("/login?next=/admin");
  }

  return { user, access };
}
