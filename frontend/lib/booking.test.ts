import { describe, expect, it } from "vitest";

import type { Service } from "./api";
import { reservedMinutes, totalReservedMinutes } from "./booking";

const service = (overrides: Partial<Service> = {}): Service => ({
  id: 1,
  name: "Balayage",
  category: "Cabello",
  category_slug: "cabello",
  price_type: "from",
  price: 270000,
  price_max: null,
  duration_min: 300,
  duration_max: null,
  description: "",
  notes: "",
  is_active: true,
  ...overrides,
});

describe("reservedMinutes", () => {
  it("uses the upper bound when a range is present", () => {
    expect(reservedMinutes(service({ duration_min: 300, duration_max: 420 }))).toBe(420);
  });

  it("uses the fixed duration when there is no range", () => {
    expect(reservedMinutes(service({ duration_min: 40, duration_max: null }))).toBe(40);
  });

  it("returns zero when the duration is unknown", () => {
    expect(reservedMinutes(service({ duration_min: null, duration_max: null }))).toBe(0);
  });
});

describe("totalReservedMinutes", () => {
  it("sums the reserved duration of every service", () => {
    const services = [
      service({ duration_min: 40 }),
      service({ id: 2, duration_min: 300, duration_max: 420 }),
    ];

    expect(totalReservedMinutes(services)).toBe(460);
  });
});
