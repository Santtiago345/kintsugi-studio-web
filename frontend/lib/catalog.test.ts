import { describe, expect, it } from "vitest";

import type { Service } from "./api";
import { durationLabel, groupServicesByCategory, priceLabel } from "./catalog";

const service = (overrides: Partial<Service> = {}): Service => ({
  id: 1,
  name: "Semipermanente",
  category: "Manicura",
  category_slug: "manicura",
  price_type: "from",
  price: 45000,
  price_max: null,
  duration_min: 100,
  duration_max: null,
  description: "",
  notes: "",
  is_active: true,
  ...overrides,
});

describe("groupServicesByCategory", () => {
  it("groups services by category following category order", () => {
    const services = [
      service({ id: 2, name: "Balayage", category: "Cabello", category_slug: "cabello" }),
      service(),
    ];
    const categories = [
      { id: 1, name: "Cabello", slug: "cabello", order: 1 },
      { id: 2, name: "Manicura", slug: "manicura", order: 2 },
    ];

    const groups = groupServicesByCategory(services, categories);

    expect(groups.map((group) => group.slug)).toEqual(["cabello", "manicura"]);
    expect(groups[0].services).toHaveLength(1);
  });
});

describe("priceLabel", () => {
  it("prefixes 'from' prices with Desde", () => {
    expect(priceLabel(service({ price_type: "from", price: 45000 }))).toBe("Desde $45.000");
  });

  it("renders a range", () => {
    expect(priceLabel(service({ price_type: "range", price: 2000, price_max: 7000 }))).toBe(
      "$2.000 – $7.000",
    );
  });
});

describe("durationLabel", () => {
  it("renders minutes", () => {
    expect(durationLabel(service({ duration_min: 40 }))).toBe("40 min");
  });

  it("renders hours and minutes", () => {
    expect(durationLabel(service({ duration_min: 100 }))).toBe("1 h 40 min");
  });

  it("renders a duration range", () => {
    expect(durationLabel(service({ duration_min: 300, duration_max: 420 }))).toBe("300–420 min");
  });

  it("renders a dash when duration is missing", () => {
    expect(durationLabel(service({ duration_min: null }))).toBe("—");
  });
});
