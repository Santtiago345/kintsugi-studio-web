import { describe, expect, it } from "vitest";

import { formatCOP, formatTimeFromIso } from "./format";

describe("formatCOP", () => {
  it("formats thousands with a dot separator", () => {
    expect(formatCOP(684000)).toBe("$684.000");
  });

  it("formats small values without separators", () => {
    expect(formatCOP(45000)).toBe("$45.000");
  });
});

describe("formatTimeFromIso", () => {
  it("renders times in the studio timezone", () => {
    expect(formatTimeFromIso("2026-11-30T15:00:00Z")).toBe("10:00 a. m.");
  });
});
