import { describe, expect, it } from "vitest";

import { buildSeries, buildTangent, parseInterval, parsePoint } from "@/lib/graph";

describe("parseInterval", () => {
  it.each([
    ["[-2, 3]", [-2, 3]],
    ["3, -2", [-10, 10]],
    ["[, 5]", [-10, 10]],
    ["", [-10, 10]],
  ])("reads %s", (text, expected) => {
    expect(parseInterval(text)).toEqual(expected);
  });
});

describe("buildSeries", () => {
  it.each(["ln(x)", "sen(x)", "Abs(x)", "log(Abs(x))", "E**x", "arctg(x)"])(
    "understands %s",
    (expression) => {
      expect(buildSeries(expression, "x", [1, 2]).parseError).toBeNull();
    }
  );

  it("uses the chosen variable", () => {
    const series = buildSeries("t**2", "t", [0, 2]);
    expect(series.y.at(-1)).toBe(4);
  });

  it("names an unknown symbol instead of drawing nothing", () => {
    expect(buildSeries("t**2", "x", [0, 2]).parseError).toContain('"t"');
  });

  it("explains when there are no real values", () => {
    expect(buildSeries("sqrt(x)", "x", [-3, -1]).parseError).toContain("valores reais");
  });

  it("waits for incomplete expressions", () => {
    expect(buildSeries("x**2 + (", "x", [0, 1]).parseError).toContain("incompleta");
  });
});

describe("parsePoint", () => {
  it("evaluates exact coordinates", () => {
    expect(parsePoint("(pi/2, 1)")).toEqual({ x: Math.PI / 2, y: 1 });
    expect(parsePoint("(1, exp(-1))")?.y).toBeCloseTo(Math.exp(-1));
  });

  it("rejects anything else", () => {
    expect(parsePoint("Reals")).toBeNull();
  });
});

describe("buildTangent", () => {
  it("finds the line at the point, in the chosen variable", () => {
    expect(buildTangent("t**2", "t", "2", [0, 3])).toEqual({
      x: 2,
      y: 4,
      slope: 4,
      lineX: [0, 3],
      lineY: [-4, 8],
    });
  });

  it("gives up where the derivative does not exist", () => {
    expect(buildTangent("1/x", "x", "0", [-1, 1])).toBeNull();
  });
});
