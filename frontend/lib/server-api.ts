import { cookies, headers } from "next/headers";

import type { AuthUser } from "./auth";
import {
  ACCESS_COOKIE,
  ACCESS_MAX_AGE,
  REFRESH_COOKIE,
  REFRESH_MAX_AGE,
  cookieOptions,
} from "./cookies";

export {
  ACCESS_COOKIE,
  ACCESS_MAX_AGE,
  REFRESH_COOKIE,
  REFRESH_MAX_AGE,
  cookieOptions,
};

const API_URL =
  process.env.API_URL ??
  process.env.NEXT_PUBLIC_API_URL ??
  "http://localhost:8000/api/v1";

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export interface TokenPair {
  access: string;
  refresh: string;
}

export interface AppointmentItem {
  id: number;
  service: { id: number; name: string };
  price: number;
  duration_min: number | null;
}

export interface Appointment {
  id: number;
  professional: string;
  professional_id: number;
  duration_min: number;
  client: number | null;
  client_name: string;
  client_phone: string;
  client_email: string;
  date: string;
  start_time: string;
  end_time: string;
  status: string;
  status_label: string;
  notes: string;
  reschedule_count: number;
  can_cancel: boolean;
  can_reschedule: boolean;
  items: AppointmentItem[];
}

export interface Client {
  id: number;
  name: string;
  phone: string;
  email: string;
  document: string;
  birthday: string | null;
  notes: string;
  is_active: boolean;
}

export interface Payment {
  id: number;
  appointment: number | null;
  appointment_label: string;
  client: number | null;
  client_name: string;
  amount: number;
  method: string;
  method_label: string;
  notes: string;
  paid_at: string;
  created_by: number | null;
  created_by_name: string | null;
}

export interface DailyCashSummary {
  date: string;
  total: number;
  count: number;
  by_method: Record<string, number>;
  by_method_count: Record<string, number>;
  expenses_total: number;
  expense_count: number;
  expenses_by_category: Record<string, number>;
  supplier_payments_total: number;
  supplier_payment_count: number;
  cash_supplier_payments: number;
  cash_income: number;
  cash_expenses: number;
  expected_cash: number;
  net: number;
}

export interface Supplier {
  id: number;
  name: string;
  document: string;
  contact_name: string;
  phone: string;
  email: string;
  address: string;
  notes: string;
  is_active: boolean;
  created_at: string;
}

export interface SupplierPayload {
  name: string;
  document?: string;
  contact_name?: string;
  phone?: string;
  email?: string;
  address?: string;
  notes?: string;
  is_active?: boolean;
}

export interface Payable {
  id: number;
  supplier: number;
  supplier_name: string;
  concept: string;
  invoice_number: string;
  amount: number;
  paid_total: number;
  balance: number;
  issue_date: string;
  due_date: string;
  status: string;
  status_label: string;
  is_overdue: boolean;
  notes: string;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface PayablePayload {
  supplier: number;
  concept: string;
  invoice_number?: string;
  amount: number;
  issue_date: string;
  due_date: string;
  notes?: string;
}

export interface SupplierPayment {
  id: number;
  payable: number;
  payable_label: string;
  supplier_name: string;
  amount: number;
  method: string;
  method_label: string;
  reference: string;
  notes: string;
  paid_at: string;
  created_by: number | null;
  created_by_name: string | null;
}

export interface SupplierPaymentPayload {
  payable: number;
  amount: number;
  method: string;
  reference?: string;
  notes?: string;
}

export interface PayableSummary {
  pending_total: number;
  pending_count: number;
  overdue_total: number;
  overdue_count: number;
  due_soon_total: number;
  paid_this_month: number;
  supplier_count: number;
}

export interface Expense {
  id: number;
  category: string;
  category_label: string;
  amount: number;
  description: string;
  notes: string;
  payment_method: string;
  payment_method_label: string;
  occurred_on: string;
  professional: number | null;
  professional_name: string | null;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface ExpensePayload {
  category: string;
  amount: number;
  description: string;
  notes?: string;
  payment_method: string;
  occurred_on: string;
  professional?: number | null;
}

export interface Professional {
  id: number;
  name: string;
  role: string;
  color: string;
  is_active: boolean;
}

export interface SegmentClient {
  id: number;
  name: string;
  phone: string;
  email: string;
  birthday: string | null;
  next_birthday: string | null;
  completed_90d: number;
  last_completed: string | null;
  total_spent_12m: number;
  segments: string[];
}

export interface SegmentSummary {
  as_of: string;
  segment: string;
  counts: Record<string, number>;
  clients: SegmentClient[];
  birthday_upcoming: SegmentClient[];
  rules: Record<string, number>;
}

export interface Referral {
  id: number;
  referrer: number;
  referrer_name: string;
  referred_name: string;
  referred_phone: string;
  referred_email: string;
  referred_client: number | null;
  referred_client_name: string | null;
  status: string;
  status_label: string;
  discount_amount: number;
  bonus_amount: number;
  total_reward: number;
  notes: string;
  converted_at: string | null;
  rewarded_at: string | null;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface ReferralPayload {
  referrer: number;
  referred_name: string;
  referred_phone?: string;
  referred_email?: string;
  referred_client?: number | null;
  notes?: string;
}

export interface GiftCard {
  id: number;
  code: string;
  initial_amount: number;
  balance: number;
  purchaser_name: string;
  recipient_name: string;
  recipient_phone: string;
  recipient_email: string;
  status: string;
  status_label: string;
  is_expired: boolean;
  expires_at: string | null;
  notes: string;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface GiftCardPayload {
  initial_amount: number;
  purchaser_name?: string;
  recipient_name: string;
  recipient_phone?: string;
  recipient_email?: string;
  expires_at?: string | null;
  notes?: string;
}

export interface GiftCardRedemption {
  id: number;
  gift_card: number;
  gift_card_code: string;
  amount: number;
  notes: string;
  redeemed_at: string;
  created_by: number | null;
  created_by_name: string | null;
}

export interface GiftCardRedeemResult {
  gift_card: GiftCard;
  redemption: GiftCardRedemption;
}

export interface SatisfactionSurvey {
  id: number;
  client: number;
  client_name: string;
  appointment: number | null;
  token: string;
  rating: number | null;
  comment: string;
  submitted_at: string | null;
  is_submitted: boolean;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface PublicSurvey {
  token: string;
  client_name: string;
  appointment_date: string | null;
  rating: number | null;
  comment: string;
  submitted_at: string | null;
  is_submitted: boolean;
}

export interface Campaign {
  id: number;
  name: string;
  segment: string;
  segment_label: string;
  channel: string;
  channel_label: string;
  message: string;
  status: string;
  status_label: string;
  scheduled_for: string | null;
  sent_at: string | null;
  notes: string;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface CampaignPayload {
  name: string;
  segment: string;
  channel: string;
  message: string;
  scheduled_for?: string | null;
  notes?: string;
}

export interface CommissionAdjustment {
  id: number;
  professional: number;
  professional_name: string;
  date: string;
  kind: string;
  kind_label: string;
  amount: number;
  concept: string;
  notes: string;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface CommissionAdjustmentPayload {
  professional: number;
  date: string;
  kind: string;
  amount: number;
  concept: string;
  notes?: string;
}

export interface SettlementPreview {
  professional: number;
  professional_name: string;
  week_start: string;
  week_end: string;
  sales_total: number;
  commission_rate: number;
  commission_amount: number;
  advances_total: number;
  bonuses_total: number;
  deductions_total: number;
  supply_expenses_total: number;
  transport_days: number;
  transport_daily_rate: number;
  transport_total: number;
  net_total: number;
  settlement_id: number | null;
  settlement_status: string | null;
}

export interface Settlement {
  id: number;
  professional: number;
  professional_name: string;
  week_start: string;
  week_end: string;
  sales_total: number;
  commission_rate: number;
  commission_amount: number;
  advances_total: number;
  bonuses_total: number;
  deductions_total: number;
  supply_expenses_total: number;
  transport_days: number;
  transport_daily_rate: number;
  transport_total: number;
  net_total: number;
  status: string;
  status_label: string;
  notes: string;
  paid_at: string | null;
  created_by: number | null;
  created_by_name: string | null;
  created_at: string;
}

export interface SettlementPayload {
  professional: number;
  week_start: string;
  commission_rate?: number;
  transport_days?: number;
  notes?: string;
}

export interface CashClosing {
  id: number;
  date: string;
  total_income: number;
  cash_income: number;
  total_expenses: number;
  cash_expenses: number;
  expected_cash: number;
  counted_cash: number;
  difference: number;
  notes: string;
  closed_by: number | null;
  closed_by_name: string | null;
  closed_at: string;
}

export interface CashClosingPayload {
  date?: string;
  counted_cash: number;
  notes?: string;
}

export interface PaymentPayload {
  amount: number;
  method: string;
  appointment?: number | null;
  client?: number | null;
  notes?: string;
  mark_completed?: boolean;
}

export interface Product {
  id: number;
  name: string;
  sku: string;
  unit: string;
  cost: number;
  price: number;
  stock: number;
  minimum_stock: number;
  notes: string;
  is_active: boolean;
}

export interface DailySummary {
  date: string;
  total: number;
  by_status: Record<string, number>;
  no_show: number;
  occupied_minutes: number;
  capacity_minutes: number;
  occupancy_rate: number;
}

export async function djangoFetch<T>(
  path: string,
  token: string,
  init: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
      ...(init.headers ?? {}),
      Authorization: `Bearer ${token}`,
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const detail = await response.text().catch(() => "");
    throw new ApiError(response.status, detail || `Request failed: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export async function loginRequest(
  username: string,
  password: string,
): Promise<TokenPair> {
  const response = await fetch(`${API_URL}/auth/token/`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({ username, password }),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(response.status, "Usuario o contraseña incorrectos.");
  }

  return response.json() as Promise<TokenPair>;
}

/**
 * Reenvía una reserva pública a Django. Si hay sesión, adjunta el token para que
 * la cita quede asociada al perfil de cliente del usuario autenticado.
 */
export async function forwardBooking(
  payload: unknown,
  access: string | null,
): Promise<Appointment> {
  const response = await fetch(`${API_URL}/appointments/`, {
    method: "POST",
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
      ...(access ? { Authorization: `Bearer ${access}` } : {}),
    },
    body: JSON.stringify(payload),
    cache: "no-store",
  });

  const body = (await response.json().catch(() => null)) as
    | { detail?: string }
    | null;

  if (!response.ok) {
    throw new ApiError(
      response.status,
      body?.detail ?? "No se pudo crear la reserva.",
    );
  }

  return body as Appointment;
}

export async function logoutRequest(access: string, refresh: string): Promise<void> {
  try {
    await fetch(`${API_URL}/auth/logout/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${access}`,
      },
      body: JSON.stringify({ refresh }),
      cache: "no-store",
    });
  } catch {
    // Cierre de sesión best-effort: las cookies se borran igualmente.
  }
}

export async function getMe(access: string): Promise<AuthUser> {
  return djangoFetch<AuthUser>("/auth/me/", access);
}

export async function refreshAccess(refresh: string): Promise<TokenPair> {
  const response = await fetch(`${API_URL}/auth/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({ refresh }),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(response.status, "No se pudo refrescar la sesión.");
  }

  const data = (await response.json()) as { access: string; refresh?: string };
  return { access: data.access, refresh: data.refresh ?? refresh };
}

export async function getAccessToken(): Promise<string | null> {
  // El middleware deja aquí el token vigente (incluido el renovado).
  const headerStore = await headers();
  const fromMiddleware = headerStore.get("x-kintsugi-access");
  if (fromMiddleware) {
    return fromMiddleware;
  }

  const store = await cookies();
  return store.get(ACCESS_COOKIE)?.value ?? null;
}

export async function getRefreshToken(): Promise<string | null> {
  const store = await cookies();
  return store.get(REFRESH_COOKIE)?.value ?? null;
}

export async function currentUser(): Promise<AuthUser | null> {
  const access = await getAccessToken();
  if (!access) {
    return null;
  }

  try {
    return await getMe(access);
  } catch {
    return null;
  }
}

export async function getDailySummary(
  access: string,
  date: string,
): Promise<DailySummary> {
  return djangoFetch<DailySummary>(
    `/dashboard/daily/?date=${encodeURIComponent(date)}`,
    access,
  );
}

export async function getAppointments(
  access: string,
  params: Record<string, string> = {},
): Promise<Appointment[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Appointment[]>(
    `/appointments/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function updateAppointmentStatus(
  access: string,
  id: number,
  status: string,
): Promise<Appointment> {
  return djangoFetch<Appointment>(`/appointments/${id}/`, access, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

export async function cancelAppointment(
  access: string,
  id: number,
): Promise<Appointment> {
  return djangoFetch<Appointment>(`/appointments/${id}/cancel/`, access, {
    method: "POST",
  });
}

export async function rescheduleAppointment(
  access: string,
  id: number,
  date: string,
  startTime: string,
): Promise<Appointment> {
  return djangoFetch<Appointment>(`/appointments/${id}/reschedule/`, access, {
    method: "POST",
    body: JSON.stringify({ date, start_time: startTime }),
  });
}

export async function getClients(access: string): Promise<Client[]> {
  return djangoFetch<Client[]>("/clients/", access);
}

export async function getClient(access: string, id: number): Promise<Client> {
  return djangoFetch<Client>(`/clients/${id}/`, access);
}

export async function getClientAppointments(
  access: string,
  id: number,
): Promise<Appointment[]> {
  return djangoFetch<Appointment[]>(`/clients/${id}/appointments/`, access);
}

export async function updateClient(
  access: string,
  id: number,
  data: Partial<Omit<Client, "id">>,
): Promise<Client> {
  return djangoFetch<Client>(`/clients/${id}/`, access, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function getProducts(access: string): Promise<Product[]> {
  return djangoFetch<Product[]>("/products/", access);
}

export async function getPayments(
  access: string,
  params: Record<string, string> = {},
): Promise<Payment[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Payment[]>(`/payments/${query ? `?${query}` : ""}`, access);
}

export async function getCashSummary(
  access: string,
  date: string,
): Promise<DailyCashSummary> {
  return djangoFetch<DailyCashSummary>(
    `/payments/daily/?date=${encodeURIComponent(date)}`,
    access,
  );
}

export async function createPayment(
  access: string,
  payload: PaymentPayload,
): Promise<Payment> {
  return djangoFetch<Payment>("/payments/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getExpenses(
  access: string,
  params: Record<string, string> = {},
): Promise<Expense[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Expense[]>(`/expenses/${query ? `?${query}` : ""}`, access);
}

export async function createExpense(
  access: string,
  payload: ExpensePayload,
): Promise<Expense> {
  return djangoFetch<Expense>("/expenses/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getCashClosings(
  access: string,
  params: Record<string, string> = {},
): Promise<CashClosing[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<CashClosing[]>(
    `/cash/closings/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createCashClosing(
  access: string,
  payload: CashClosingPayload,
): Promise<CashClosing> {
  return djangoFetch<CashClosing>("/cash/closings/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getProfessionals(access: string): Promise<Professional[]> {
  return djangoFetch<Professional[]>("/professionals/", access);
}

export async function getSettlementPreviews(
  access: string,
  weekStart: string,
): Promise<SettlementPreview[]> {
  return djangoFetch<SettlementPreview[]>(
    `/commissions/settlements/preview/?week_start=${encodeURIComponent(weekStart)}`,
    access,
  );
}

export async function getSettlements(
  access: string,
  params: Record<string, string> = {},
): Promise<Settlement[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Settlement[]>(
    `/commissions/settlements/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createSettlement(
  access: string,
  payload: SettlementPayload,
): Promise<Settlement> {
  return djangoFetch<Settlement>("/commissions/settlements/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function paySettlement(
  access: string,
  id: number,
): Promise<Settlement> {
  return djangoFetch<Settlement>(`/commissions/settlements/${id}/pay/`, access, {
    method: "POST",
  });
}

export async function getCommissionAdjustments(
  access: string,
  params: Record<string, string> = {},
): Promise<CommissionAdjustment[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<CommissionAdjustment[]>(
    `/commissions/adjustments/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createCommissionAdjustment(
  access: string,
  payload: CommissionAdjustmentPayload,
): Promise<CommissionAdjustment> {
  return djangoFetch<CommissionAdjustment>("/commissions/adjustments/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getSuppliers(
  access: string,
  params: Record<string, string> = {},
): Promise<Supplier[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Supplier[]>(`/suppliers/${query ? `?${query}` : ""}`, access);
}

export async function createSupplier(
  access: string,
  payload: SupplierPayload,
): Promise<Supplier> {
  return djangoFetch<Supplier>("/suppliers/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getPayables(
  access: string,
  params: Record<string, string> = {},
): Promise<Payable[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Payable[]>(`/payables/${query ? `?${query}` : ""}`, access);
}

export async function createPayable(
  access: string,
  payload: PayablePayload,
): Promise<Payable> {
  return djangoFetch<Payable>("/payables/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getPayableSummary(
  access: string,
): Promise<PayableSummary> {
  return djangoFetch<PayableSummary>("/payables/summary/", access);
}

export async function getSupplierPayments(
  access: string,
  params: Record<string, string> = {},
): Promise<SupplierPayment[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<SupplierPayment[]>(
    `/supplier-payments/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createSupplierPayment(
  access: string,
  payload: SupplierPaymentPayload,
): Promise<SupplierPayment> {
  return djangoFetch<SupplierPayment>("/supplier-payments/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getClientSegments(
  access: string,
  segment: string,
): Promise<SegmentSummary> {
  return djangoFetch<SegmentSummary>(
    `/crm/segments/?segment=${encodeURIComponent(segment)}`,
    access,
  );
}

export async function getReferrals(
  access: string,
  params: Record<string, string> = {},
): Promise<Referral[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Referral[]>(
    `/crm/referrals/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createReferral(
  access: string,
  payload: ReferralPayload,
): Promise<Referral> {
  return djangoFetch<Referral>("/crm/referrals/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function convertReferral(
  access: string,
  id: number,
  referredClient?: number,
): Promise<Referral> {
  return djangoFetch<Referral>(`/crm/referrals/${id}/convert/`, access, {
    method: "POST",
    body: JSON.stringify(
      referredClient ? { referred_client: referredClient } : {},
    ),
  });
}

export async function rewardReferral(
  access: string,
  id: number,
): Promise<Referral> {
  return djangoFetch<Referral>(`/crm/referrals/${id}/reward/`, access, {
    method: "POST",
  });
}

export async function getGiftCards(
  access: string,
  params: Record<string, string> = {},
): Promise<GiftCard[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<GiftCard[]>(
    `/crm/gift-cards/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createGiftCard(
  access: string,
  payload: GiftCardPayload,
): Promise<GiftCard> {
  return djangoFetch<GiftCard>("/crm/gift-cards/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function redeemGiftCard(
  access: string,
  id: number,
  payload: { amount: number; notes?: string },
): Promise<GiftCardRedeemResult> {
  return djangoFetch<GiftCardRedeemResult>(
    `/crm/gift-cards/${id}/redeem/`,
    access,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export async function getGiftCardRedemptions(
  access: string,
  params: Record<string, string> = {},
): Promise<GiftCardRedemption[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<GiftCardRedemption[]>(
    `/crm/gift-card-redemptions/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function getSurveys(
  access: string,
  params: Record<string, string> = {},
): Promise<SatisfactionSurvey[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<SatisfactionSurvey[]>(
    `/crm/surveys/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createSurvey(
  access: string,
  payload: { client: number; appointment?: number | null },
): Promise<SatisfactionSurvey> {
  return djangoFetch<SatisfactionSurvey>("/crm/surveys/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getCampaigns(
  access: string,
  params: Record<string, string> = {},
): Promise<Campaign[]> {
  const query = new URLSearchParams(params).toString();
  return djangoFetch<Campaign[]>(
    `/crm/campaigns/${query ? `?${query}` : ""}`,
    access,
  );
}

export async function createCampaign(
  access: string,
  payload: CampaignPayload,
): Promise<Campaign> {
  return djangoFetch<Campaign>("/crm/campaigns/", access, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getPublicSurvey(token: string): Promise<PublicSurvey> {
  const response = await fetch(
    `${API_URL}/surveys/public/${encodeURIComponent(token)}/`,
    { cache: "no-store" },
  );
  if (!response.ok) {
    throw new ApiError(response.status, "Encuesta no encontrada.");
  }
  return response.json() as Promise<PublicSurvey>;
}

export async function submitPublicSurvey(
  token: string,
  payload: { rating: number; comment?: string },
): Promise<PublicSurvey> {
  const response = await fetch(
    `${API_URL}/surveys/public/${encodeURIComponent(token)}/`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store",
    },
  );
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as
      | { detail?: string }
      | null;
    throw new ApiError(response.status, body?.detail ?? "No se pudo enviar.");
  }
  return response.json() as Promise<PublicSurvey>;
}
