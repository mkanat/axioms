import {
  computeSpanRange,
  type DConstraints,
  type DRelationAB,
  type DRelationAZ,
  type DRelationBZ,
  type DSolution,
  type Interval1D,
  LENS_HALF_HEIGHT,
  type SimilarityRelation,
  solveD,
} from "./geometry.js";

const SVG_NS = "http://www.w3.org/2000/svg";

const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT_1D = 360;
const CANVAS_HEIGHT_2D = 540;
const LINE_Y_B_ONLY = 195;
const LINE_Y_WITH_D = 205;
const A_X = 140;
const Z_X = 660;

// 2D Vesica Piscis layout (unit length AZ = LENS_R)
const LENS_CX = 400;
const LENS_CY = 290;
const LENS_R = 240;
const LENS_A_X = LENS_CX - LENS_R / 2;
const LENS_Z_X = LENS_CX + LENS_R / 2;
const LENS_TOP_Y = LENS_CY - LENS_R * LENS_HALF_HEIGHT;
const LENS_BOT_Y = LENS_CY + LENS_R * LENS_HALF_HEIGHT;

const COLOR_A = "#1d4ed8";
const COLOR_Z = "#0f766e";
const COLOR_MID = "#b91c1c";
const COLOR_D = "#7c3aed";

interface VisualizerState {
  relation: SimilarityRelation;
  hasD: boolean;
  d: DConstraints;
}

const DEFAULT_D: DConstraints = {
  az: "any",
  ab: "any",
  bz: "any",
};

function requireEl<T extends Element>(
  doc: Document,
  id: string,
  ctor: abstract new(...args: never[]) => T,
): T {
  const node = doc.getElementById(id);
  if (!(node instanceof ctor)) {
    throw new Error(`Missing or invalid element #${id}`);
  }
  return node;
}

function mapUnitToX(t: number): number {
  return A_X + t * (Z_X - A_X);
}

function fmtCoord(n: number): string {
  return n.toFixed(2);
}

function isDRelationAZ(v: string): v is DRelationAZ {
  return v === "any" || v === "closer-a" || v === "equal" || v === "closer-z";
}

function isDRelationAB(v: string): v is DRelationAB {
  return v === "any" || v === "closer-a" || v === "equal" || v === "closer-b";
}

function isDRelationBZ(v: string): v is DRelationBZ {
  return v === "any" || v === "closer-b" || v === "equal" || v === "closer-z";
}

function describePosition1D(t: number): string {
  if (t === 0) {
    return "<strong>A</strong>";
  }
  if (t === 0.25) {
    return "halfway between <strong>A</strong> and the midpoint";
  }
  if (t === 0.5) {
    return "the midpoint of <strong>A</strong> and <strong>Z</strong>";
  }
  if (t === 0.75) {
    return "halfway between the midpoint and <strong>Z</strong>";
  }
  return "<strong>Z</strong>";
}

function describeIntervals1D(
  intervals: readonly Interval1D[],
  points: readonly number[],
): string {
  if (intervals.length === 0 && points.length === 1) {
    const pt = points[0];
    if (pt !== undefined) {
      return `<strong>D</strong> is pinned to a <strong>single exact spot</strong>: ${
        describePosition1D(pt)
      }. All active comparisons fit in 1 dimension.`;
    }
  }

  if (intervals.length === 1 && points.length === 0) {
    const iv = intervals[0];
    if (iv !== undefined) {
      if (iv.start === 0 && iv.end === 1) {
        return "<strong>D</strong> can lie anywhere between <strong>A</strong> and <strong>Z</strong> (excluding <strong>A</strong> and <strong>Z</strong> themselves, by <em>Difference</em>). Collapses to 1 dimension.";
      }
      return `<strong>D</strong> can lie anywhere between ${
        describePosition1D(iv.start)
      } and ${
        describePosition1D(iv.end)
      } (excluding the open boundaries), across all valid placements of <strong>B</strong>. Collapses to 1 dimension.`;
    }
  }

  if (intervals.length === 2 && points.length === 0) {
    const first = intervals[0];
    const second = intervals[1];
    if (
      first !== undefined
      && second !== undefined
      && first.end === 0.5
      && second.start === 0.5
    ) {
      if (first.start === 0 && second.end === 1) {
        return "<strong>D</strong> can lie anywhere between <strong>A</strong> and <strong>Z</strong> except at the midpoint where <strong>B</strong> is fixed (and excluding <strong>A</strong> and <strong>Z</strong>). Collapses to 1 dimension.";
      }
      return `<strong>D</strong> can lie between ${
        describePosition1D(first.start)
      } and the midpoint, or between the midpoint and ${
        describePosition1D(second.end)
      } (excluding the open boundaries and <strong>B</strong>'s fixed spot). Collapses to 1 dimension.`;
    }
  }

  const parts = [
    ...intervals.map(
      (iv) =>
        `between ${describePosition1D(iv.start)} and ${
          describePosition1D(iv.end)
        }`,
    ),
    ...points.map((pt) => `at ${describePosition1D(pt)}`),
  ];
  return `<strong>D</strong> can lie ${
    parts.join(", or ")
  }. Collapses to 1 dimension.`;
}

export function mountVisualizer(doc: Document = document): void {
  const state: VisualizerState = {
    relation: "equal",
    hasD: false,
    d: { ...DEFAULT_D },
  };

  const svg = requireEl(doc, "scene", SVGSVGElement);
  const readoutBox = requireEl(doc, "readoutBox", HTMLElement);
  const readoutHeading = requireEl(doc, "readoutHeading", HTMLElement);
  const rangeDescription = requireEl(doc, "rangeDescription", HTMLElement);
  const toggleDBtn = requireEl(doc, "toggleDBtn", HTMLButtonElement);
  const resetDBtn = requireEl(doc, "resetDBtn", HTMLButtonElement);
  const pointDIntro = requireEl(doc, "pointDIntro", HTMLElement);
  const dControls = requireEl(doc, "dControls", HTMLElement);

  const bChoiceButtons = Array.from(
    doc.querySelectorAll<HTMLButtonElement>(".choice-btn"),
  );
  const dChoiceButtons = Array.from(
    doc.querySelectorAll<HTMLButtonElement>("[data-d-group]"),
  );

  function svgEl<K extends keyof SVGElementTagNameMap>(
    tag: K,
    attrs: Record<string, string | number> = {},
    text: string | null = null,
  ): SVGElementTagNameMap[K] {
    const node = doc.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, String(v));
    }
    if (text !== null) {
      node.textContent = text;
    }
    return node;
  }

  function setViewBox(width: number, height: number): void {
    svg.setAttribute("viewBox", `0 0 ${String(width)} ${String(height)}`);
  }

  function hasAnyDConstraint(): boolean {
    return state.d.az !== "any" || state.d.ab !== "any" || state.d.bz !== "any";
  }

  function updateReadout(solution: DSolution | null): void {
    readoutBox.classList.remove("contradiction");

    if (solution === null) {
      readoutHeading.textContent = "Range of Possible Locations for B";
      if (state.relation === "closer-a") {
        rangeDescription.innerHTML =
          "<strong>B</strong> can lie anywhere between <strong>A</strong> and the midpoint (excluding <strong>A</strong> itself, by <em>Difference</em>, and excluding the midpoint).";
      } else if (state.relation === "closer-z") {
        rangeDescription.innerHTML =
          "<strong>B</strong> can lie anywhere between the midpoint and <strong>Z</strong> (excluding <strong>Z</strong> itself, by <em>Difference</em>, and excluding the midpoint).";
      } else {
        rangeDescription.innerHTML =
          "<strong>B</strong> is pinned to a <strong>single exact spot</strong>: halfway between <strong>A</strong> and <strong>Z</strong>.";
      }
      return;
    }

    if (solution.status === "contradiction") {
      readoutBox.classList.add("contradiction");
      readoutHeading.textContent = "No Valid Locations for D";
      rangeDescription.textContent = solution.reason;
      return;
    }

    readoutHeading.textContent = "True Union Range for D";
    if (solution.dimension === "1d") {
      rangeDescription.innerHTML = describeIntervals1D(
        solution.intervals,
        solution.points,
      );
      return;
    }

    const { left, midline, right } = solution.regions;
    if (left && midline && right) {
      rangeDescription.innerHTML =
        "No single-line arrangement can satisfy these relationships, so space expands to <strong>2 dimensions</strong> within the bounds of <strong>A</strong> and <strong>Z</strong>. Across all valid placements of <strong>B</strong>, <strong>D</strong> can lie anywhere inside the bounded lens (excluding <strong>A</strong> and <strong>Z</strong>).";
    } else if (midline && !left && !right) {
      const sharedNote = state.relation === "equal"
        ? " Both <strong>B</strong> and <strong>D</strong> lie along this midline, at different spots."
        : "";
      rangeDescription.innerHTML =
        `No single-line arrangement can satisfy these relationships, so space expands to <strong>2 dimensions</strong>. <strong>D</strong> can lie anywhere along the vertical midline within the bounds of <strong>A</strong> and <strong>Z</strong>.${sharedNote}`;
    } else if (left) {
      rangeDescription.innerHTML =
        "No single-line arrangement can satisfy these relationships, so space expands to <strong>2 dimensions</strong>. Across all valid placements of <strong>B</strong>, <strong>D</strong> can lie anywhere in the left half of the bounded lens (closer to <strong>A</strong> than to <strong>Z</strong>, excluding <strong>A</strong> and the midline).";
    } else {
      rangeDescription.innerHTML =
        "No single-line arrangement can satisfy these relationships, so space expands to <strong>2 dimensions</strong>. Across all valid placements of <strong>B</strong>, <strong>D</strong> can lie anywhere in the right half of the bounded lens (closer to <strong>Z</strong> than to <strong>A</strong>, excluding <strong>Z</strong> and the midline).";
    }
  }

  function drawPill(
    x: number,
    y: number,
    width: number,
    text: string,
    options: {
      readonly fill?: string;
      readonly stroke?: string;
      readonly textFill?: string;
      readonly role?: string;
    } = {},
  ): void {
    svg.appendChild(
      svgEl("rect", {
        x,
        y,
        width,
        height: 30,
        rx: 15,
        fill: options.fill ?? "#f8fafc",
        stroke: options.stroke ?? "#cbd5e1",
        "stroke-width": 1.1,
      }),
    );
    const textAttrs: Record<string, string | number> = {
      x: x + width / 2,
      y: y + 19.5,
      class: "svg-badge-text",
      fill: options.textFill ?? "#0f172a",
    };
    if (options.role !== undefined) {
      textAttrs["data-role"] = options.role;
    }
    svg.appendChild(svgEl("text", textAttrs, text));
  }

  function drawEndpointDot(
    name: "A" | "Z",
    x: number,
    y: number,
    color: string,
    labelOffsetX: number,
    labelOffsetY: number,
  ): void {
    svg.appendChild(
      svgEl("circle", {
        cx: x,
        cy: y,
        r: 8,
        fill: color,
        stroke: "#ffffff",
        "stroke-width": 2.2,
        "data-role": name === "A" ? "endpoint-a" : "endpoint-z",
      }),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: x + labelOffsetX,
          y: y + labelOffsetY,
          class: "svg-pt-label",
          fill: color,
        },
        name,
      ),
    );
  }

  function renderBOnly(): void {
    setViewBox(CANVAS_WIDTH, CANVAS_HEIGHT_1D);
    const span = computeSpanRange(A_X, Z_X);

    svg.appendChild(
      svgEl("rect", {
        width: CANVAS_WIDTH,
        height: CANVAS_HEIGHT_1D,
        fill: "#ffffff",
      }),
    );

    svg.appendChild(
      svgEl("line", {
        x1: span.startX,
        y1: LINE_Y_B_ONLY,
        x2: span.endX,
        y2: LINE_Y_B_ONLY,
        stroke: "#cbd5e1",
        "stroke-width": 2.6,
        "stroke-dasharray": "6,4",
      }),
    );

    if (state.relation === "closer-a") {
      svg.appendChild(
        svgEl("rect", {
          x: A_X,
          y: LINE_Y_B_ONLY - 16,
          width: span.midpointX - A_X,
          height: 32,
          fill: "rgba(29, 78, 216, 0.14)",
          "data-role": "b-band",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: A_X,
          y1: LINE_Y_B_ONLY,
          x2: span.midpointX,
          y2: LINE_Y_B_ONLY,
          stroke: COLOR_A,
          "stroke-width": 4.8,
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: span.midpointX,
          cy: LINE_Y_B_ONLY,
          r: 6.5,
          fill: "#ffffff",
          stroke: COLOR_A,
          "stroke-width": 2.2,
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: A_X,
          cy: LINE_Y_B_ONLY,
          r: 13,
          fill: "#ffffff",
          stroke: COLOR_A,
          "stroke-width": 1.4,
          "stroke-dasharray": "3,2.5",
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: (A_X + span.midpointX) / 2,
            y: LINE_Y_B_ONLY - 38,
            class: "svg-region-label",
            fill: COLOR_A,
          },
          "Possible locations for B",
        ),
      );
    } else if (state.relation === "closer-z") {
      svg.appendChild(
        svgEl("rect", {
          x: span.midpointX,
          y: LINE_Y_B_ONLY - 16,
          width: Z_X - span.midpointX,
          height: 32,
          fill: "rgba(15, 118, 110, 0.14)",
          "data-role": "b-band",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: span.midpointX,
          y1: LINE_Y_B_ONLY,
          x2: Z_X,
          y2: LINE_Y_B_ONLY,
          stroke: COLOR_Z,
          "stroke-width": 4.8,
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: span.midpointX,
          cy: LINE_Y_B_ONLY,
          r: 6.5,
          fill: "#ffffff",
          stroke: COLOR_Z,
          "stroke-width": 2.2,
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: Z_X,
          cy: LINE_Y_B_ONLY,
          r: 13,
          fill: "#ffffff",
          stroke: COLOR_Z,
          "stroke-width": 1.4,
          "stroke-dasharray": "3,2.5",
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: (span.midpointX + Z_X) / 2,
            y: LINE_Y_B_ONLY - 38,
            class: "svg-region-label",
            fill: COLOR_Z,
          },
          "Possible locations for B",
        ),
      );
    } else {
      svg.appendChild(
        svgEl("circle", {
          cx: span.midpointX,
          cy: LINE_Y_B_ONLY,
          r: 18,
          fill: "rgba(185, 28, 28, 0.16)",
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: span.midpointX,
          cy: LINE_Y_B_ONLY,
          r: 7,
          fill: COLOR_MID,
          stroke: "#ffffff",
          "stroke-width": 2.2,
          "data-role": "b-point",
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: span.midpointX,
            y: LINE_Y_B_ONLY - 28,
            class: "svg-pt-label",
            fill: COLOR_MID,
          },
          "B",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: span.midpointX,
            y: LINE_Y_B_ONLY - 56,
            class: "svg-region-label",
            fill: COLOR_MID,
          },
          "Single exact location for B",
        ),
      );
    }

    drawEndpointDot("A", A_X, LINE_Y_B_ONLY, COLOR_A, 0, 32);
    drawEndpointDot("Z", Z_X, LINE_Y_B_ONLY, COLOR_Z, 0, 32);

    const pillText = state.relation === "closer-a"
      ? "B is more similar to A"
      : state.relation === "closer-z"
      ? "B is more similar to Z"
      : "B is equally different from A and Z";
    const pillW = state.relation === "equal" ? 268 : 190;
    drawPill(20, 18, pillW, pillText, { role: "status-pill" });
  }

  function drawBTrackBelow1D(lineY: number): void {
    const midX = mapUnitToX(0.5);
    if (state.relation === "closer-a") {
      svg.appendChild(
        svgEl("rect", {
          x: A_X,
          y: lineY,
          width: midX - A_X,
          height: 20,
          fill: "rgba(29, 78, 216, 0.12)",
          "data-role": "b-band",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: A_X,
          y1: lineY + 20,
          x2: midX,
          y2: lineY + 20,
          stroke: COLOR_A,
          "stroke-width": 2,
          "stroke-dasharray": "4,3",
          opacity: 0.75,
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: (A_X + midX) / 2,
            y: lineY + 42,
            class: "svg-sub-label",
            fill: COLOR_A,
          },
          "Possible locations for B",
        ),
      );
    } else if (state.relation === "closer-z") {
      svg.appendChild(
        svgEl("rect", {
          x: midX,
          y: lineY,
          width: Z_X - midX,
          height: 20,
          fill: "rgba(15, 118, 110, 0.12)",
          "data-role": "b-band",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: midX,
          y1: lineY + 20,
          x2: Z_X,
          y2: lineY + 20,
          stroke: COLOR_Z,
          "stroke-width": 2,
          "stroke-dasharray": "4,3",
          opacity: 0.75,
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: (midX + Z_X) / 2,
            y: lineY + 42,
            class: "svg-sub-label",
            fill: COLOR_Z,
          },
          "Possible locations for B",
        ),
      );
    } else {
      svg.appendChild(
        svgEl("circle", {
          cx: midX,
          cy: lineY,
          r: 14,
          fill: "rgba(185, 28, 28, 0.14)",
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: midX,
          cy: lineY,
          r: 6.5,
          fill: COLOR_MID,
          stroke: "#ffffff",
          "stroke-width": 2,
          "data-role": "b-point",
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: midX,
            y: lineY + 34,
            class: "svg-pt-label",
            fill: COLOR_MID,
          },
          "B",
        ),
      );
    }
  }

  function drawLegend(y: number, bLabel: string, dLabel: string): void {
    const bColor = state.relation === "closer-a"
      ? COLOR_A
      : state.relation === "closer-z"
      ? COLOR_Z
      : COLOR_MID;
    const bFill = state.relation === "closer-a"
      ? "rgba(29, 78, 216, 0.18)"
      : state.relation === "closer-z"
      ? "rgba(15, 118, 110, 0.18)"
      : "rgba(185, 28, 28, 0.22)";

    const startX = 210;
    svg.appendChild(
      svgEl("rect", {
        x: startX,
        y: y - 10,
        width: 14,
        height: 12,
        rx: 3,
        fill: bFill,
        stroke: bColor,
        "stroke-width": 1.4,
      }),
    );
    svg.appendChild(
      svgEl("text", { x: startX + 20, y, class: "svg-legend-text" }, bLabel),
    );

    const dStartX = 435;
    svg.appendChild(
      svgEl("rect", {
        x: dStartX,
        y: y - 10,
        width: 14,
        height: 12,
        rx: 3,
        fill: "rgba(124, 58, 237, 0.22)",
        stroke: COLOR_D,
        "stroke-width": 1.6,
      }),
    );
    svg.appendChild(
      svgEl("text", { x: dStartX + 20, y, class: "svg-legend-text" }, dLabel),
    );
  }

  function renderContradiction(reason: string): void {
    setViewBox(CANVAS_WIDTH, CANVAS_HEIGHT_1D);
    const lineY = LINE_Y_WITH_D;

    svg.appendChild(
      svgEl("rect", {
        width: CANVAS_WIDTH,
        height: CANVAS_HEIGHT_1D,
        fill: "#ffffff",
      }),
    );

    drawBTrackBelow1D(lineY);

    svg.appendChild(
      svgEl("line", {
        x1: A_X,
        y1: lineY,
        x2: Z_X,
        y2: lineY,
        stroke: "#cbd5e1",
        "stroke-width": 2.6,
        "stroke-dasharray": "6,4",
      }),
    );

    svg.appendChild(
      svgEl("rect", {
        x: 150,
        y: 92,
        width: 500,
        height: 62,
        rx: 12,
        fill: "#fef2f2",
        stroke: "#fecaca",
        "stroke-width": 1.2,
        "data-role": "contradiction-banner",
      }),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: CANVAS_WIDTH / 2,
          y: 117,
          class: "svg-region-label",
          fill: COLOR_MID,
        },
        "Contradiction — no valid locations for D",
      ),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: CANVAS_WIDTH / 2,
          y: 138,
          class: "svg-sub-label",
          fill: "#7f1d1d",
        },
        reason.length > 78 ? `${reason.slice(0, 75)}...` : reason,
      ),
    );

    drawEndpointDot("A", A_X, lineY, COLOR_A, 0, 32);
    drawEndpointDot("Z", Z_X, lineY, COLOR_Z, 0, 32);

    drawPill(20, 18, 282, "No valid locations for D (contradiction)", {
      fill: "#fef2f2",
      stroke: "#fca5a5",
      textFill: COLOR_MID,
      role: "dimension-pill",
    });
  }

  function renderWithD1D(
    intervals: readonly Interval1D[],
    points: readonly number[],
  ): void {
    setViewBox(CANVAS_WIDTH, CANVAS_HEIGHT_1D);
    const lineY = LINE_Y_WITH_D;

    svg.appendChild(
      svgEl("rect", {
        width: CANVAS_WIDTH,
        height: CANVAS_HEIGHT_1D,
        fill: "#ffffff",
      }),
    );

    const relevantTicks = new Set<number>([0.5]);
    for (const iv of intervals) {
      if (iv.start === 0.25 || iv.start === 0.75) {
        relevantTicks.add(iv.start);
      }
      if (iv.end === 0.25 || iv.end === 0.75) {
        relevantTicks.add(iv.end);
      }
    }
    for (const pt of points) {
      if (pt === 0.25 || pt === 0.75) {
        relevantTicks.add(pt);
      }
    }

    for (const tick of relevantTicks) {
      const tx = mapUnitToX(tick);
      svg.appendChild(
        svgEl("line", {
          x1: tx,
          y1: lineY - 38,
          x2: tx,
          y2: lineY + 30,
          stroke: "#e2e8f0",
          "stroke-width": 1.3,
          "stroke-dasharray": "4,3",
        }),
      );
    }

    if (state.relation !== "equal") {
      drawBTrackBelow1D(lineY);
    }

    svg.appendChild(
      svgEl("line", {
        x1: A_X,
        y1: lineY,
        x2: Z_X,
        y2: lineY,
        stroke: "#cbd5e1",
        "stroke-width": 2.6,
        "stroke-dasharray": "6,4",
      }),
    );

    const openBoundaries = new Set<number>();
    let touchesA = false;
    let touchesZ = false;

    for (const iv of intervals) {
      const x1 = mapUnitToX(iv.start);
      const x2 = mapUnitToX(iv.end);
      svg.appendChild(
        svgEl("rect", {
          x: x1,
          y: lineY - 24,
          width: x2 - x1,
          height: 24,
          fill: "rgba(124, 58, 237, 0.18)",
          "data-role": "d-interval",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1,
          y1: lineY,
          x2,
          y2: lineY,
          stroke: COLOR_D,
          "stroke-width": 4.8,
        }),
      );

      if (!iv.startClosed) {
        if (iv.start === 0) {
          touchesA = true;
        } else {
          openBoundaries.add(iv.start);
        }
      }
      if (!iv.endClosed) {
        if (iv.end === 1) {
          touchesZ = true;
        } else {
          openBoundaries.add(iv.end);
        }
      }
    }

    if (touchesA) {
      svg.appendChild(
        svgEl("circle", {
          cx: A_X,
          cy: lineY,
          r: 13,
          fill: "#ffffff",
          stroke: COLOR_D,
          "stroke-width": 1.5,
          "stroke-dasharray": "3,2.5",
        }),
      );
    }
    if (touchesZ) {
      svg.appendChild(
        svgEl("circle", {
          cx: Z_X,
          cy: lineY,
          r: 13,
          fill: "#ffffff",
          stroke: COLOR_D,
          "stroke-width": 1.5,
          "stroke-dasharray": "3,2.5",
        }),
      );
    }

    for (const boundary of openBoundaries) {
      const bx = mapUnitToX(boundary);
      if (boundary === 0.5 && state.relation === "equal") {
        svg.appendChild(
          svgEl("circle", {
            cx: bx,
            cy: lineY,
            r: 12.5,
            fill: "none",
            stroke: COLOR_D,
            "stroke-width": 1.6,
            "stroke-dasharray": "3,2.5",
            "data-role": "d-open-boundary",
          }),
        );
      } else {
        svg.appendChild(
          svgEl("circle", {
            cx: bx,
            cy: lineY,
            r: 6,
            fill: "#ffffff",
            stroke: COLOR_D,
            "stroke-width": 2.2,
            "data-role": "d-open-boundary",
          }),
        );
      }
    }

    if (state.relation === "equal") {
      drawBTrackBelow1D(lineY);
    }

    for (const pt of points) {
      const px = mapUnitToX(pt);
      svg.appendChild(
        svgEl("circle", {
          cx: px,
          cy: lineY,
          r: 18,
          fill: "rgba(124, 58, 237, 0.18)",
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: px,
          cy: lineY,
          r: 7,
          fill: COLOR_D,
          stroke: "#ffffff",
          "stroke-width": 2.2,
          "data-role": "d-point",
        }),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: px,
            y: lineY - 28,
            class: "svg-pt-label",
            fill: COLOR_D,
          },
          "D",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          {
            x: px,
            y: lineY - 56,
            class: "svg-region-label",
            fill: COLOR_D,
          },
          "Single exact location for D",
        ),
      );
    }

    if (intervals.length > 0) {
      const first = intervals[0];
      const last = intervals[intervals.length - 1];
      if (first !== undefined && last !== undefined) {
        const labelX = (mapUnitToX(first.start) + mapUnitToX(last.end)) / 2;
        svg.appendChild(
          svgEl(
            "text",
            {
              x: labelX,
              y: lineY - 46,
              class: "svg-region-label",
              fill: COLOR_D,
            },
            "Possible locations for D",
          ),
        );
      }
    }

    drawEndpointDot("A", A_X, lineY, COLOR_A, 0, 32);
    drawEndpointDot("Z", Z_X, lineY, COLOR_Z, 0, 32);

    drawPill(20, 18, 124, "1 dimension", {
      fill: "#f1f5f9",
      stroke: "#cbd5e1",
      textFill: "#334155",
      role: "dimension-pill",
    });

    const bLegend = state.relation === "equal"
      ? "Fixed location of B"
      : "Possible locations for B";
    const dLegend = intervals.length === 0
      ? "Single exact location for D"
      : "Possible locations for D";
    drawLegend(332, bLegend, dLegend);
  }

  function addLensDefs(fullLensPath: string, hatchColor: string | null): void {
    const defs = svgEl("defs");
    const clip = svgEl("clipPath", { id: "lens-clip" });
    clip.appendChild(svgEl("path", { d: fullLensPath }));
    defs.appendChild(clip);

    if (hatchColor !== null) {
      const pattern = svgEl("pattern", {
        id: "b-hatch",
        width: 10,
        height: 10,
        patternUnits: "userSpaceOnUse",
        patternTransform: "rotate(45)",
      });
      pattern.appendChild(
        svgEl("line", {
          x1: 0,
          y1: 0,
          x2: 0,
          y2: 10,
          stroke: hatchColor,
          "stroke-width": 2.2,
          opacity: 0.24,
        }),
      );
      defs.appendChild(pattern);
    }
    svg.appendChild(defs);
  }

  function renderWithD2D(regions: {
    readonly left: boolean;
    readonly midline: boolean;
    readonly right: boolean;
  }): void {
    setViewBox(CANVAS_WIDTH, CANVAS_HEIGHT_2D);

    svg.appendChild(
      svgEl("rect", {
        width: CANVAS_WIDTH,
        height: CANVAS_HEIGHT_2D,
        fill: "#ffffff",
      }),
    );

    const cx = fmtCoord(LENS_CX);
    const topY = fmtCoord(LENS_TOP_Y);
    const botY = fmtCoord(LENS_BOT_Y);
    const rad = fmtCoord(LENS_R);

    const leftHalfPath =
      `M ${cx} ${topY} A ${rad} ${rad} 0 0 0 ${cx} ${botY} L ${cx} ${topY} Z`;
    const rightHalfPath =
      `M ${cx} ${topY} A ${rad} ${rad} 0 0 1 ${cx} ${botY} L ${cx} ${topY} Z`;
    const fullLensPath =
      `M ${cx} ${topY} A ${rad} ${rad} 0 0 1 ${cx} ${botY} A ${rad} ${rad} 0 0 1 ${cx} ${topY} Z`;
    const leftArcPath = `M ${cx} ${topY} A ${rad} ${rad} 0 0 0 ${cx} ${botY}`;
    const rightArcPath = `M ${cx} ${topY} A ${rad} ${rad} 0 0 1 ${cx} ${botY}`;

    const hatchColor = state.relation === "closer-a"
      ? COLOR_A
      : state.relation === "closer-z"
      ? COLOR_Z
      : null;
    addLensDefs(fullLensPath, hatchColor);

    svg.appendChild(
      svgEl("path", {
        d: fullLensPath,
        fill: "#f8fafc",
      }),
    );

    if (state.relation === "closer-a") {
      svg.appendChild(
        svgEl("path", {
          d: leftHalfPath,
          fill: "url(#b-hatch)",
          "data-role": "b-region-2d",
          "data-shape": "left",
        }),
      );
    } else if (state.relation === "closer-z") {
      svg.appendChild(
        svgEl("path", {
          d: rightHalfPath,
          fill: "url(#b-hatch)",
          "data-role": "b-region-2d",
          "data-shape": "right",
        }),
      );
    }

    const { left, midline, right } = regions;
    const fullLens = left && midline && right;
    const sharedMidline = state.relation === "equal" && midline && !left
      && !right;

    if (fullLens) {
      svg.appendChild(
        svgEl("path", {
          d: fullLensPath,
          fill: "rgba(124, 58, 237, 0.20)",
          stroke: COLOR_D,
          "stroke-width": 2.4,
          "data-role": "d-region-2d",
          "data-shape": "full",
        }),
      );
    } else if (left && !midline && !right) {
      svg.appendChild(
        svgEl("path", {
          d: leftHalfPath,
          fill: "rgba(124, 58, 237, 0.22)",
          "data-role": "d-region-2d",
          "data-shape": "left",
        }),
      );
      svg.appendChild(
        svgEl("path", {
          d: leftArcPath,
          fill: "none",
          stroke: COLOR_D,
          "stroke-width": 2.6,
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: state.relation === "equal" ? LENS_CX - 3 : LENS_CX,
          y1: LENS_TOP_Y,
          x2: state.relation === "equal" ? LENS_CX - 3 : LENS_CX,
          y2: LENS_BOT_Y,
          stroke: COLOR_D,
          "stroke-width": 1.8,
          "stroke-dasharray": "5,4",
          "clip-path": "url(#lens-clip)",
        }),
      );
    } else if (right && !midline && !left) {
      svg.appendChild(
        svgEl("path", {
          d: rightHalfPath,
          fill: "rgba(124, 58, 237, 0.22)",
          "data-role": "d-region-2d",
          "data-shape": "right",
        }),
      );
      svg.appendChild(
        svgEl("path", {
          d: rightArcPath,
          fill: "none",
          stroke: COLOR_D,
          "stroke-width": 2.6,
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: state.relation === "equal" ? LENS_CX + 3 : LENS_CX,
          y1: LENS_TOP_Y,
          x2: state.relation === "equal" ? LENS_CX + 3 : LENS_CX,
          y2: LENS_BOT_Y,
          stroke: COLOR_D,
          "stroke-width": 1.8,
          "stroke-dasharray": "5,4",
          "clip-path": "url(#lens-clip)",
        }),
      );
    } else if (sharedMidline) {
      // Two crisp zero-width-style parallel strokes for B (red) and D (purple)
      svg.appendChild(
        svgEl("line", {
          x1: LENS_CX - 2.2,
          y1: LENS_TOP_Y,
          x2: LENS_CX - 2.2,
          y2: LENS_BOT_Y,
          stroke: COLOR_MID,
          "stroke-width": 2.8,
          "clip-path": "url(#lens-clip)",
          "data-role": "b-region-2d",
          "data-shape": "midline",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: LENS_CX + 2.2,
          y1: LENS_TOP_Y,
          x2: LENS_CX + 2.2,
          y2: LENS_BOT_Y,
          stroke: COLOR_D,
          "stroke-width": 2.8,
          "clip-path": "url(#lens-clip)",
          "data-role": "d-region-2d",
          "data-shape": "midline",
        }),
      );
    } else if (midline) {
      svg.appendChild(
        svgEl("line", {
          x1: LENS_CX,
          y1: LENS_TOP_Y,
          x2: LENS_CX,
          y2: LENS_BOT_Y,
          stroke: COLOR_D,
          "stroke-width": 3.2,
          "stroke-linecap": "round",
          "data-role": "d-region-2d",
          "data-shape": "midline",
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: LENS_CX,
          cy: LENS_TOP_Y,
          r: 4,
          fill: COLOR_D,
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: LENS_CX,
          cy: LENS_BOT_Y,
          r: 4,
          fill: COLOR_D,
        }),
      );
    }

    if (state.relation === "equal" && !sharedMidline) {
      svg.appendChild(
        svgEl("line", {
          x1: LENS_CX,
          y1: LENS_TOP_Y,
          x2: LENS_CX,
          y2: LENS_BOT_Y,
          stroke: "#ffffff",
          "stroke-width": 6,
          "clip-path": "url(#lens-clip)",
        }),
      );
      svg.appendChild(
        svgEl("line", {
          x1: LENS_CX,
          y1: LENS_TOP_Y,
          x2: LENS_CX,
          y2: LENS_BOT_Y,
          stroke: COLOR_MID,
          "stroke-width": 3,
          "data-role": "b-region-2d",
          "data-shape": "midline",
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: LENS_CX,
          cy: LENS_TOP_Y,
          r: 4,
          fill: COLOR_MID,
        }),
      );
      svg.appendChild(
        svgEl("circle", {
          cx: LENS_CX,
          cy: LENS_BOT_Y,
          r: 4,
          fill: COLOR_MID,
        }),
      );
    }

    if (!fullLens) {
      svg.appendChild(
        svgEl("path", {
          d: fullLensPath,
          fill: "none",
          stroke: "#94a3b8",
          "stroke-width": 1.6,
        }),
      );
    }

    svg.appendChild(
      svgEl("line", {
        x1: LENS_A_X,
        y1: LENS_CY,
        x2: LENS_Z_X,
        y2: LENS_CY,
        stroke: "#cbd5e1",
        "stroke-width": 1.6,
        "stroke-dasharray": "5,4",
      }),
    );

    if (left) {
      svg.appendChild(
        svgEl("circle", {
          cx: LENS_A_X,
          cy: LENS_CY,
          r: 13,
          fill: "#ffffff",
          stroke: COLOR_D,
          "stroke-width": 1.5,
          "stroke-dasharray": "3,2.5",
        }),
      );
    }
    if (right) {
      svg.appendChild(
        svgEl("circle", {
          cx: LENS_Z_X,
          cy: LENS_CY,
          r: 13,
          fill: "#ffffff",
          stroke: COLOR_D,
          "stroke-width": 1.5,
          "stroke-dasharray": "3,2.5",
        }),
      );
    }

    drawEndpointDot("A", LENS_A_X, LENS_CY, COLOR_A, -24, 6);
    drawEndpointDot("Z", LENS_Z_X, LENS_CY, COLOR_Z, 24, 6);

    if (sharedMidline) {
      svg.appendChild(
        svgEl(
          "text",
          { x: 162, y: 175, class: "svg-region-label", fill: COLOR_MID },
          "Possible locations for B",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 162, y: 194, class: "svg-sub-label", fill: "#64748b" },
          "Vertical midline (red)",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 638, y: 175, class: "svg-region-label", fill: COLOR_D },
          "Possible locations for D",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 638, y: 194, class: "svg-sub-label", fill: "#64748b" },
          "Vertical midline (purple, different spot)",
        ),
      );
    } else if (fullLens) {
      if (state.relation === "equal") {
        svg.appendChild(
          svgEl(
            "text",
            { x: 158, y: 175, class: "svg-region-label", fill: COLOR_MID },
            "Possible locations for B",
          ),
        );
        svg.appendChild(
          svgEl(
            "text",
            { x: 158, y: 194, class: "svg-sub-label", fill: "#64748b" },
            "Center vertical midline",
          ),
        );
      }
      svg.appendChild(
        svgEl(
          "text",
          { x: 645, y: 175, class: "svg-region-label", fill: COLOR_D },
          "Possible locations for D",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 645, y: 194, class: "svg-sub-label", fill: "#64748b" },
          "Anywhere inside the bounds of A and Z",
        ),
      );
    } else if (midline && !left && !right) {
      svg.appendChild(
        svgEl(
          "text",
          { x: 635, y: 175, class: "svg-region-label", fill: COLOR_D },
          "Possible locations for D",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 635, y: 194, class: "svg-sub-label", fill: "#64748b" },
          "Entire midline within the bounds",
        ),
      );
    } else if (left) {
      svg.appendChild(
        svgEl(
          "text",
          { x: 158, y: 175, class: "svg-region-label", fill: COLOR_D },
          "Possible locations for D",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 158, y: 194, class: "svg-sub-label", fill: "#64748b" },
          "Left half of the bounded lens",
        ),
      );
      if (state.relation === "equal") {
        svg.appendChild(
          svgEl(
            "text",
            { x: 642, y: 175, class: "svg-region-label", fill: COLOR_MID },
            "Possible locations for B",
          ),
        );
        svg.appendChild(
          svgEl(
            "text",
            { x: 642, y: 194, class: "svg-sub-label", fill: "#64748b" },
            "Center vertical midline",
          ),
        );
      }
    } else {
      if (state.relation === "equal") {
        svg.appendChild(
          svgEl(
            "text",
            { x: 158, y: 175, class: "svg-region-label", fill: COLOR_MID },
            "Possible locations for B",
          ),
        );
        svg.appendChild(
          svgEl(
            "text",
            { x: 158, y: 194, class: "svg-sub-label", fill: "#64748b" },
            "Center vertical midline",
          ),
        );
      }
      svg.appendChild(
        svgEl(
          "text",
          { x: 642, y: 175, class: "svg-region-label", fill: COLOR_D },
          "Possible locations for D",
        ),
      );
      svg.appendChild(
        svgEl(
          "text",
          { x: 642, y: 194, class: "svg-sub-label", fill: "#64748b" },
          "Right half of the bounded lens",
        ),
      );
    }

    drawPill(20, 18, 178, "2 dimensions required", {
      fill: "rgba(124, 58, 237, 0.12)",
      stroke: COLOR_D,
      textFill: "#5b21b6",
      role: "dimension-pill",
    });
    drawPill(208, 18, 274, "No single-line placement fits these rules", {
      fill: "#f8fafc",
      stroke: "#cbd5e1",
      textFill: "#475569",
    });

    const bLegend = state.relation === "equal"
      ? "Possible locations for B (midline)"
      : "Possible locations for B (hatched)";
    drawLegend(525, bLegend, "Possible locations for D");
  }

  function syncControlsUI(): void {
    toggleDBtn.textContent = state.hasD ? "Remove Point D" : "+ Add Point D";
    toggleDBtn.classList.toggle("active", state.hasD);
    pointDIntro.hidden = state.hasD;
    dControls.hidden = !state.hasD;
    resetDBtn.hidden = !state.hasD || !hasAnyDConstraint();

    bChoiceButtons.forEach((b) => {
      const active = b.dataset["rel"] === state.relation;
      b.classList.toggle("active", active);
      b.setAttribute("aria-checked", String(active));
    });

    dChoiceButtons.forEach((btn) => {
      const group = btn.dataset["dGroup"];
      const val = btn.dataset["dVal"];
      let active = false;
      if (group === "az") {
        active = val === state.d.az;
      } else if (group === "ab") {
        active = val === state.d.ab;
      } else if (group === "bz") {
        active = val === state.d.bz;
      }
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-checked", String(active));
    });
  }

  function render(): void {
    svg.innerHTML = "";
    syncControlsUI();

    if (!state.hasD) {
      renderBOnly();
      updateReadout(null);
      return;
    }

    const solution = solveD(state.relation, state.d);
    if (solution.status === "contradiction") {
      renderContradiction(solution.reason);
    } else if (solution.dimension === "1d") {
      renderWithD1D(solution.intervals, solution.points);
    } else {
      renderWithD2D(solution.regions);
    }
    updateReadout(solution);
  }

  bChoiceButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const rel = btn.dataset["rel"];
      if (rel !== "closer-a" && rel !== "equal" && rel !== "closer-z") {
        return;
      }
      state.relation = rel;
      render();
    });
  });

  toggleDBtn.addEventListener("click", () => {
    state.hasD = !state.hasD;
    if (!state.hasD) {
      state.d = { ...DEFAULT_D };
    }
    render();
  });

  resetDBtn.addEventListener("click", () => {
    state.d = { ...DEFAULT_D };
    render();
  });

  dChoiceButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const group = btn.dataset["dGroup"];
      const val = btn.dataset["dVal"];
      if (val === undefined) {
        return;
      }
      if (group === "az" && isDRelationAZ(val)) {
        state.d = { ...state.d, az: val };
      } else if (group === "ab" && isDRelationAB(val)) {
        state.d = { ...state.d, ab: val };
      } else if (group === "bz" && isDRelationBZ(val)) {
        state.d = { ...state.d, bz: val };
      } else {
        return;
      }
      render();
    });
  });

  render();
}

if (
  typeof document !== "undefined"
  && document.getElementById("scene") !== null
) {
  mountVisualizer(document);
}
