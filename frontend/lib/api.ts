export type PriceType = "fixed" | "from" | "range";

export interface ServiceCategory {
  id: number;
  name: string;
  slug: string;
  order: number;
}

export interface Service {
  id: number;
  name: string;
  category: string;
  category_slug: string;
  price_type: PriceType;
  price: number;
  price_max: number | null;
  duration_min: number | null;
  duration_max: number | null;
  description: string;
  notes: string;
  is_active: boolean;
}

export interface Professional {
  id: number;
  name: string;
  role: string;
  color: string;
  is_active: boolean;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getCategories(): Promise<ServiceCategory[]> {
  return getJson<ServiceCategory[]>("/categories/");
}

export function getServices(): Promise<Service[]> {
  return getJson<Service[]>("/services/");
}

export function getProfessionals(): Promise<Professional[]> {
  return getJson<Professional[]>("/professionals/");
}
