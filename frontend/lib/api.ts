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
  popularity?: number;
}

export interface Professional {
  id: number;
  name: string;
  role: string;
  color: string;
  is_active: boolean;
}

export interface AvailabilitySlot {
  start: string;
  end: string;
}

export interface AvailabilityResponse {
  professional: string;
  date: string;
  duration: number;
  slots: AvailabilitySlot[];
}

export interface AppointmentItem {
  id: number;
  service: Service;
  price: number;
  duration_min: number | null;
}

export interface Appointment {
  id: number;
  professional: string;
  client_name: string;
  client_phone: string;
  client_email: string;
  date: string;
  start_time: string;
  end_time: string;
  duration_min?: number;
  status: string;
  status_label: string;
  notes: string;
  reschedule_count?: number;
  can_cancel?: boolean;
  can_reschedule?: boolean;
  items: AppointmentItem[];
}

export interface AppointmentPayload {
  professional: number;
  services: number[];
  date: string;
  start_time: string;
  client_name: string;
  client_phone?: string;
  client_email?: string;
  notes?: string;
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

export function getServiceProfessionals(serviceId: number): Promise<Professional[]> {
  return getJson<Professional[]>(`/services/${serviceId}/professionals/`);
}

export function getAvailability(
  professionalId: number,
  date: string,
  duration: number,
): Promise<AvailabilityResponse> {
  const params = new URLSearchParams({
    professional: String(professionalId),
    date,
    duration: String(duration),
  });
  return getJson<AvailabilityResponse>(`/availability/?${params.toString()}`);
}

export async function createAppointment(payload: AppointmentPayload): Promise<Appointment> {
  const response = await fetch("/api/book", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new Error(body?.detail ?? `Request failed: ${response.status}`);
  }
  return response.json() as Promise<Appointment>;
}
