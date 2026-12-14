import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { beforeEach, describe, expect, it } from "vitest";
import { mountVisualizer } from "../src/app.js";
import type {
  DConstraints,
  DRelationAB,
  DRelationAZ,
  DRelationBZ,
  SimilarityRelation,
} from "../src/geometry.js";

const INDEX_HTML_PATH = resolve(import.meta.dirname, "..", "index.html");
const INDEX_HTML = readFileSync(INDEX_HTML_PATH, "utf8");

const A_X = 140;
const Z_X = 660;
const SPAN_PX = Z_X - A_X;
const LENS_HALF_H = Math.sqrt(3) / 2;

const B_RELS: readonly SimilarityRelation[] = ["closer-a", "equal", "closer-z"];
const D_AZ_VALS: readonly DRelationAZ[] = [
  "any",
  "closer-a",
  "equal",
  "closer-z",
];
const D_AB_VALS: readonly DRelationAB[] = [
  "any",
  "closer-a",
  "equal",
  "closer-b",
];
const D_BZ_VALS: readonly DRelationBZ[] = [
  "any",
  "closer-b",
  "equal",
  "closer-z",
];

function loadFreshApp(): void {
  const parsed = new DOMParser().parseFromString(INDEX_HTML, "text/html");
  document.body.replaceChildren(
    ...Array.from(
      parsed.body.childNodes,
      (node) => document.importNode(node, true),
    ),
  );
  mountVisualizer(document);
}

function getButton(selector: string): HTMLButtonElement {
  const el = document.querySelector(selector);
  if (!(el instanceof HTMLButtonElement)) {
    throw new Error(`Expected button matching ${selector}`);
  }
  return el;
}

function clickB(rel: SimilarityRelation): void {
  getButton(`.choice-btn[data-rel="${rel}"]`).click();
}

function clickD(
  group: "az" | "ab" | "bz",
  val: DRelationAZ | DRelationAB | DRelationBZ,
): void {
  getButton(`[data-d-group="${group}"][data-d-val="${val}"]`).click();
}

function getScene(): SVGSVGElement {
  const el = document.getElementById("scene");
  if (!(el instanceof SVGSVGElement)) {
    throw new Error("Missing #scene SVGSVGElement");
  }
  return el;
}

function getNumberAttr(el: Element, name: string): number {
  const raw = el.getAttribute(name);
  if (raw === null) {
    throw new Error(`Missing attribute ${name} on <${el.tagName}>`);
  }
  const parsed = Number(raw);
  if (Number.isNaN(parsed)) {
    throw new Error(`Non-numeric attribute ${name}="${raw}"`);
  }
  return parsed;
}

function allVisibleText(): string {
  const svgTexts = Array.from(getScene().querySelectorAll("text")).map(
    (t) => t.textContent,
  );
  const readout = document.getElementById("readoutBox")?.textContent ?? "";
  return [...svgTexts, readout].join("\n");
}

/**
 * Independent first-principles 1D geometric oracle (shares NO code with
 * geometry.ts): tests whether a concrete 1D point B in B's allowed domain on
 * (0, 1) \ {D} exists such that (DA, DB, DZ) satisfies all active constraints.
 */
function satisfiesPair1D(
  b: number,
  d: number,
  c: DConstraints,
  eps = 1e-9,
): boolean {
  if (Math.abs(d - b) <= eps) {
    return false;
  }
  const dA = d;
  const dZ = 1 - d;
  const dB = Math.abs(d - b);

  if (c.az === "closer-a" && !(dA < dZ - eps)) {
    return false;
  }
  if (c.az === "equal" && Math.abs(dA - dZ) > eps) {
    return false;
  }
  if (c.az === "closer-z" && !(dZ < dA - eps)) {
    return false;
  }

  if (c.ab === "closer-a" && !(dA < dB - eps)) {
    return false;
  }
  if (c.ab === "equal" && Math.abs(dA - dB) > eps) {
    return false;
  }
  if (c.ab === "closer-b" && !(dB < dA - eps)) {
    return false;
  }

  if (c.bz === "closer-b" && !(dB < dZ - eps)) {
    return false;
  }
  if (c.bz === "equal" && Math.abs(dB - dZ) > eps) {
    return false;
  }
  if (c.bz === "closer-z" && !(dZ < dB - eps)) {
    return false;
  }
  return true;
}

function existsWitnessB1D(
  d: number,
  bRel: SimilarityRelation,
  c: DConstraints,
): boolean {
  const candidates: number[] = [];
  if (bRel === "equal") {
    candidates.push(0.5);
  } else {
    const lo = bRel === "closer-a" ? 0 : 0.5;
    const hi = bRel === "closer-a" ? 0.5 : 1;
    // Exact roots for |d - b| = d and |d - b| = 1 - d, plus nearby & grid probes
    const raw = [
      2 * d,
      2 * d - 1,
      lo + 1e-5,
      hi - 1e-5,
      (lo + hi) / 2,
      d - 1e-5,
      d + 1e-5,
      2 * d - 1e-5,
      2 * d + 1e-5,
      2 * d - 1 - 1e-5,
      2 * d - 1 + 1e-5,
    ];
    for (let i = 1; i < 32; i++) {
      raw.push(lo + ((hi - lo) * i) / 32);
    }
    for (const bx of raw) {
      if (bx > lo + 1e-12 && bx < hi - 1e-12) {
        candidates.push(bx);
      }
    }
  }
  return candidates.some((b) => satisfiesPair1D(b, d, c));
}

/**
 * Independent first-principles 2D Euclidean witness search inside the unit
 * vesica piscis (A = (0,0), Z = (1,0), XA <= 1, XZ <= 1).
 */
function existsWitnessB2D(
  dx: number,
  dy: number,
  bRel: SimilarityRelation,
  c: DConstraints,
): boolean {
  const eps = 1e-7;
  const dA = Math.hypot(dx, dy);
  const dZ = Math.hypot(dx - 1, dy);
  const candidates: [number, number][] = [];

  if (bRel === "equal") {
    for (let i = -80; i <= 80; i++) {
      candidates.push([0.5, (i / 80) * LENS_HALF_H]);
    }
    for (const r of [dA, dZ]) {
      const rem = r * r - (dx - 0.5) * (dx - 0.5);
      if (rem >= 0) {
        const s = Math.sqrt(rem);
        for (const by of [dy + s, dy - s]) {
          if (Math.abs(by) <= LENS_HALF_H + 1e-9) {
            candidates.push([
              0.5,
              Math.max(-LENS_HALF_H, Math.min(LENS_HALF_H, by)),
            ]);
          }
        }
      }
    }
  } else {
    const isLeft = bRel === "closer-a";
    for (let ix = 1; ix <= 20; ix++) {
      const bx = isLeft ? (ix / 21) * 0.5 : 0.5 + (ix / 21) * 0.5;
      const yMax = bx <= 0.5
        ? Math.sqrt(Math.max(0, 1 - (bx - 1) * (bx - 1)))
        : Math.sqrt(Math.max(0, 1 - bx * bx));
      for (let iy = -10; iy <= 10; iy++) {
        candidates.push([bx, (iy / 10) * yMax]);
      }
      for (const r of [dA, dZ]) {
        const rem = r * r - (bx - dx) * (bx - dx);
        if (rem >= 0) {
          const s = Math.sqrt(rem);
          for (const by of [dy + s, dy - s]) {
            if (Math.abs(by) <= yMax - 1e-9) {
              candidates.push([bx, by]);
            }
          }
        }
      }
    }
  }

  for (const [bx, by] of candidates) {
    const bA = Math.hypot(bx, by);
    const bZ = Math.hypot(bx - 1, by);
    if (bA <= eps || bZ <= eps || bA > 1 + 1e-7 || bZ > 1 + 1e-7) {
      continue;
    }
    if (Math.hypot(bx - dx, by - dy) <= eps) {
      continue;
    }
    if (bRel === "closer-a" && !(bA < bZ - eps)) {
      continue;
    }
    if (bRel === "closer-z" && !(bZ < bA - eps)) {
      continue;
    }
    if (bRel === "equal" && Math.abs(bA - bZ) > eps) {
      continue;
    }

    const dB = Math.hypot(dx - bx, dy - by);
    if (c.az === "closer-a" && !(dA < dZ - eps)) {
      continue;
    }
    if (c.az === "equal" && Math.abs(dA - dZ) > eps) {
      continue;
    }
    if (c.az === "closer-z" && !(dZ < dA - eps)) {
      continue;
    }
    if (c.ab === "closer-a" && !(dA < dB - eps)) {
      continue;
    }
    if (c.ab === "equal" && Math.abs(dA - dB) > eps) {
      continue;
    }
    if (c.ab === "closer-b" && !(dB < dA - eps)) {
      continue;
    }
    if (c.bz === "closer-b" && !(dB < dZ - eps)) {
      continue;
    }
    if (c.bz === "equal" && Math.abs(dB - dZ) > eps) {
      continue;
    }
    if (c.bz === "closer-z" && !(dZ < dB - eps)) {
      continue;
    }
    return true;
  }
  return false;
}

/**
 * Extracts the exact [0, 1] intervals and pinned points actually rendered on
 * the SVG for Point D in 1D mode.
 */
function readRendered1DRangeFromSVG(): {
  readonly intervals: readonly {
    readonly start: number;
    readonly end: number;
  }[];
  readonly points: readonly number[];
} {
  const scene = getScene();
  const intervals = Array.from(
    scene.querySelectorAll("[data-role=\"d-interval\"]"),
  ).map((rect) => {
    const x = getNumberAttr(rect, "x");
    const width = getNumberAttr(rect, "width");
    expect(x).toBeGreaterThanOrEqual(A_X - 1e-6);
    expect(x + width).toBeLessThanOrEqual(Z_X + 1e-6);
    return {
      start: (x - A_X) / SPAN_PX,
      end: (x + width - A_X) / SPAN_PX,
    };
  });

  const points = Array.from(
    scene.querySelectorAll("[data-role=\"d-point\"]"),
  ).map((circle) => {
    const cx = getNumberAttr(circle, "cx");
    expect(cx).toBeGreaterThanOrEqual(A_X - 1e-6);
    expect(cx).toBeLessThanOrEqual(Z_X + 1e-6);
    return (cx - A_X) / SPAN_PX;
  });

  return { intervals, points };
}

function isInsideRendered1D(
  t: number,
  rendered: {
    readonly intervals: readonly {
      readonly start: number;
      readonly end: number;
    }[];
    readonly points: readonly number[];
  },
): boolean {
  for (const pt of rendered.points) {
    if (Math.abs(t - pt) <= 1e-6) {
      return true;
    }
  }
  for (const iv of rendered.intervals) {
    if (t > iv.start + 1e-6 && t < iv.end - 1e-6) {
      return true;
    }
  }
  return false;
}

describe("Relational Space Visualizer (end-to-end app behavior)", () => {
  beforeEach(() => {
    loadFreshApp();
  });

  it("defaults B to equally different from A and Z with Point D hidden", () => {
    const equalBtn = getButton(".choice-btn[data-rel=\"equal\"]");
    expect(equalBtn.classList.contains("active")).toBe(true);
    expect(equalBtn.getAttribute("aria-checked")).toBe("true");

    const scene = getScene();
    expect(scene.getAttribute("viewBox")).toBe("0 0 800 360");

    const bDot = scene.querySelector("[data-role=\"b-point\"]");
    expect(bDot).not.toBeNull();
    if (bDot !== null) {
      expect(getNumberAttr(bDot, "cx")).toBe((A_X + Z_X) / 2);
    }

    const dControls = document.getElementById("dControls");
    expect(dControls?.hidden).toBe(true);
    expect(getButton("#toggleDBtn").textContent).toBe("+ Add Point D");
    expect(allVisibleText()).not.toMatch(/[<>=≤≥]/);
  });

  it("updates B's bounded 1D range and readout when switching B's similarity", () => {
    clickB("closer-a");
    let band = getScene().querySelector("[data-role=\"b-band\"]");
    expect(band).not.toBeNull();
    if (band !== null) {
      expect(getNumberAttr(band, "x")).toBe(A_X);
      expect(getNumberAttr(band, "width")).toBe(SPAN_PX / 2);
    }
    expect(getScene().querySelector("[data-role=\"b-point\"]")).toBeNull();

    clickB("closer-z");
    band = getScene().querySelector("[data-role=\"b-band\"]");
    expect(band).not.toBeNull();
    if (band !== null) {
      expect(getNumberAttr(band, "x")).toBe((A_X + Z_X) / 2);
      expect(getNumberAttr(band, "width")).toBe(SPAN_PX / 2);
    }

    clickB("equal");
    expect(getScene().querySelector("[data-role=\"b-band\"]")).toBeNull();
    expect(getScene().querySelector("[data-role=\"b-point\"]")).not.toBeNull();
  });

  it("supports adding, clearing, and removing Point D cleanly", () => {
    const toggleBtn = getButton("#toggleDBtn");
    const resetBtn = getButton("#resetDBtn");
    const dControls = document.getElementById("dControls");

    expect(resetBtn.hidden).toBe(true);

    // Add Point D
    toggleBtn.click();
    expect(dControls?.hidden).toBe(false);
    expect(toggleBtn.textContent).toBe("Remove Point D");
    expect(resetBtn.hidden).toBe(true);

    // Strictly D's three comparison groups exist
    const groups = new Set(
      Array.from(document.querySelectorAll("[data-d-group]")).map((el) =>
        el.getAttribute("data-d-group")
      ),
    );
    expect([...groups].sort()).toEqual(["ab", "az", "bz"]);

    // With B fixed at midpoint and D unconstrained, D spans (0, 0.5) U (0.5, 1)
    const initialRange = readRendered1DRangeFromSVG();
    expect(initialRange.intervals).toEqual([
      { start: 0, end: 0.5 },
      { start: 0.5, end: 1 },
    ]);
    expect(
      getScene().querySelectorAll("[data-role=\"d-open-boundary\"]").length,
    ).toBe(1);

    // Selecting a constraint reveals Clear D
    clickD("az", "closer-a");
    expect(resetBtn.hidden).toBe(false);
    expect(readRendered1DRangeFromSVG().intervals).toEqual([
      { start: 0, end: 0.5 },
    ]);

    // Clear D restores all three groups to Any
    resetBtn.click();
    expect(resetBtn.hidden).toBe(true);
    expect(
      getButton("[data-d-group=\"az\"][data-d-val=\"any\"]").classList.contains(
        "active",
      ),
    ).toBe(true);

    // Remove Point D resets constraints and returns to B-only view
    clickD("az", "equal");
    expect(getScene().getAttribute("viewBox")).toBe("0 0 800 540");
    toggleBtn.click();
    expect(dControls?.hidden).toBe(true);
    expect(getScene().getAttribute("viewBox")).toBe("0 0 800 360");

    // Re-adding starts fresh at Any
    toggleBtn.click();
    expect(getScene().getAttribute("viewBox")).toBe("0 0 800 360");
    expect(resetBtn.hidden).toBe(true);
  });

  it("renders key mathematical edge cases accurately in the DOM and SVG", () => {
    getButton("#toggleDBtn").click();

    // 1. B = closer-a, D equally different from A and B, closer to A than Z:
    // Because B ranges over (0, 0.5), D = B/2 has true union (0, 0.25) (NOT a single dot!)
    clickB("closer-a");
    clickD("az", "closer-a");
    clickD("ab", "equal");
    clickD("bz", "closer-b");
    const unionQuarter = readRendered1DRangeFromSVG();
    expect(unionQuarter.points).toEqual([]);
    expect(unionQuarter.intervals).toEqual([{ start: 0, end: 0.25 }]);

    // 2. B = closer-a, D equally different from A and Z, closer to B than A:
    // Pins D to the exact single point 0.5 in 1D!
    clickD("az", "equal");
    clickD("ab", "closer-b");
    clickD("bz", "closer-b");
    const pinnedMid = readRendered1DRangeFromSVG();
    expect(pinnedMid.intervals).toEqual([]);
    expect(pinnedMid.points).toEqual([0.5]);

    // 3. Switching B to equal makes D on midpoint collide with B -> auto-expands to 2D midline,
    // with B and D rendered side-by-side on opposite sides of the vertical midline
    clickB("equal");
    expect(getScene().getAttribute("viewBox")).toBe("0 0 800 540");
    const bMidlineEl = getScene().querySelector("[data-role=\"b-region-2d\"]");
    const dMidlineEl = getScene().querySelector("[data-role=\"d-region-2d\"]");
    expect(bMidlineEl?.getAttribute("data-shape")).toBe("midline");
    expect(dMidlineEl?.getAttribute("data-shape")).toBe("midline");
    if (bMidlineEl !== null && dMidlineEl !== null) {
      expect(getNumberAttr(bMidlineEl, "x1")).toBeLessThan(
        getNumberAttr(dMidlineEl, "x1"),
      );
    }
    expect(allVisibleText()).toContain("Possible locations for B");
    expect(allVisibleText()).toContain("Possible locations for D");

    // 4. Cyclic contradiction (DA < DB, DB < DZ, DZ < DA): never locks buttons, shows contradiction
    clickD("ab", "closer-a");
    clickD("bz", "closer-b");
    clickD("az", "closer-z");
    expect(
      document
        .getElementById("readoutBox")
        ?.classList.contains("contradiction"),
    ).toBe(true);
    expect(
      getScene().querySelector("[data-role=\"contradiction-banner\"]"),
    ).not.toBeNull();
    expect(getScene().querySelector("[data-role=\"d-interval\"]")).toBeNull();
    expect(getScene().querySelector("[data-role=\"d-point\"]")).toBeNull();
    expect(getScene().querySelector("[data-role=\"d-region-2d\"]")).toBeNull();
    const disabledButtons = Array.from(
      document.querySelectorAll("button"),
    ).filter((b) => b.disabled);
    expect(disabledButtons).toEqual([]);
  });

  it("matches first-principles 1D and 2D geometry across all 192 UI combinations", () => {
    getButton("#toggleDBtn").click();

    const probe1D = [
      0.01,
      0.1,
      0.24,
      0.25,
      0.26,
      0.35,
      0.49,
      0.5,
      0.51,
      0.65,
      0.74,
      0.75,
      0.76,
      0.9,
      0.99,
    ];
    const probe2D: readonly {
      readonly x: number;
      readonly y: number;
      readonly region: "left" | "midline" | "right";
    }[] = [
      { x: 0.1, y: 0, region: "left" },
      { x: 0.25, y: 0.3, region: "left" },
      { x: 0.45, y: -0.7, region: "left" },
      { x: 0.5, y: 0, region: "midline" },
      { x: 0.5, y: 0.4, region: "midline" },
      { x: 0.5, y: LENS_HALF_H, region: "midline" },
      { x: 0.55, y: 0.7, region: "right" },
      { x: 0.75, y: -0.3, region: "right" },
      { x: 0.9, y: 0, region: "right" },
    ];

    let countContradiction = 0;
    let count1D = 0;
    let count2D = 0;

    for (const bRel of B_RELS) {
      clickB(bRel);
      for (const az of D_AZ_VALS) {
        clickD("az", az);
        for (const ab of D_AB_VALS) {
          clickD("ab", ab);
          for (const bz of D_BZ_VALS) {
            clickD("bz", bz);
            const c: DConstraints = { az, ab, bz };
            const scene = getScene();
            const readoutBox = document.getElementById("readoutBox");
            const pillText =
              scene.querySelector("[data-role=\"dimension-pill\"]")
                ?.textContent ?? "";

            // Never show difference-ranking math symbols anywhere in UI text
            expect(allVisibleText()).not.toMatch(/[<>=≤≥]/);

            // Check first-principles 1D realizability
            const has1DWitness = probe1D.some((d) =>
              existsWitnessB1D(d, bRel, c)
            );

            if (readoutBox?.classList.contains("contradiction") === true) {
              countContradiction++;
              expect(scene.getAttribute("viewBox")).toBe("0 0 800 360");
              expect(pillText).toContain("contradiction");
              expect(has1DWitness).toBe(false);
              for (const pt of probe2D) {
                expect(existsWitnessB2D(pt.x, pt.y, bRel, c)).toBe(false);
              }
            } else if (scene.getAttribute("viewBox") === "0 0 800 360") {
              count1D++;
              expect(pillText).toBe("1 dimension");
              expect(has1DWitness).toBe(true);
              const rendered = readRendered1DRangeFromSVG();
              expect(
                rendered.intervals.length + rendered.points.length,
              ).toBeGreaterThan(0);

              for (const d of probe1D) {
                expect(isInsideRendered1D(d, rendered)).toBe(
                  existsWitnessB1D(d, bRel, c),
                );
              }
            } else {
              count2D++;
              expect(scene.getAttribute("viewBox")).toBe("0 0 800 540");
              expect(pillText).toBe("2 dimensions required");
              expect(has1DWitness).toBe(false);

              const bRegionEl = scene.querySelector(
                "[data-role=\"b-region-2d\"]",
              );
              const expectedBShape = bRel === "closer-a"
                ? "left"
                : bRel === "closer-z"
                ? "right"
                : "midline";
              expect(bRegionEl?.getAttribute("data-shape")).toBe(
                expectedBShape,
              );

              const regionEl = scene.querySelector(
                "[data-role=\"d-region-2d\"]",
              );
              const shape = regionEl?.getAttribute("data-shape");
              expect(["left", "midline", "right", "full"]).toContain(shape);

              for (const pt of probe2D) {
                const renderedIncludes = shape === "full"
                  || shape === pt.region;
                expect(renderedIncludes).toBe(
                  existsWitnessB2D(pt.x, pt.y, bRel, c),
                );
              }
            }
          }
        }
      }
    }

    expect(countContradiction + count1D + count2D).toBe(192);
    expect(countContradiction).toBe(42);
    expect(count1D).toBe(92);
    expect(count2D).toBe(58);
  });
});
