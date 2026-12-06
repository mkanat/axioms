import { computeSpanRange, type SimilarityRelation } from "./geometry.js";

const SVG_NS = "http://www.w3.org/2000/svg";

const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT = 360;
const LINE_Y = 195;
const A_X = 140;
const Z_X = 660;

interface VisualizerState {
  relation: SimilarityRelation;
}

const state: VisualizerState = {
  relation: "closer-a",
};

function requireEl<T extends Element>(
  id: string,
  ctor: abstract new (...args: never[]) => T,
): T {
  const node = document.getElementById(id);
  if (!(node instanceof ctor)) {
    throw new Error(`Missing or invalid element #${id}`);
  }
  return node;
}

const svg = requireEl("scene", SVGSVGElement);
const rangeDescription = requireEl("rangeDescription", HTMLElement);

const choiceButtons = Array.from(
  document.querySelectorAll<HTMLButtonElement>(".choice-btn"),
);

function svgEl<K extends keyof SVGElementTagNameMap>(
  tag: K,
  attrs: Record<string, string | number> = {},
  text: string | null = null,
): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    node.setAttribute(k, String(v));
  }
  if (text !== null) {
    node.textContent = text;
  }
  return node;
}

function updateReadout(): void {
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
}

function render(): void {
  svg.innerHTML = "";
  const span = computeSpanRange(A_X, Z_X);

  svg.appendChild(
    svgEl("rect", {
      width: CANVAS_WIDTH,
      height: CANVAS_HEIGHT,
      fill: "#ffffff",
    }),
  );

  // Base span strictly between A and Z (nothing beyond them)
  svg.appendChild(
    svgEl("line", {
      x1: span.startX,
      y1: LINE_Y,
      x2: span.endX,
      y2: LINE_Y,
      stroke: "#cbd5e1",
      "stroke-width": 2.6,
      "stroke-dasharray": "6,4",
    }),
  );

  if (state.relation === "closer-a") {
    svg.appendChild(
      svgEl("rect", {
        x: A_X,
        y: LINE_Y - 16,
        width: span.midpointX - A_X,
        height: 32,
        fill: "rgba(29, 78, 216, 0.14)",
      }),
    );
    svg.appendChild(
      svgEl("line", {
        x1: A_X,
        y1: LINE_Y,
        x2: span.midpointX,
        y2: LINE_Y,
        stroke: "#1d4ed8",
        "stroke-width": 4.8,
      }),
    );
    // Open excluded midpoint boundary
    svg.appendChild(
      svgEl("circle", {
        cx: span.midpointX,
        cy: LINE_Y,
        r: 6.5,
        fill: "#ffffff",
        stroke: "#1d4ed8",
        "stroke-width": 2.2,
      }),
    );
    // Open exclusion halo around A (Difference: B is not A)
    svg.appendChild(
      svgEl("circle", {
        cx: A_X,
        cy: LINE_Y,
        r: 13,
        fill: "#ffffff",
        stroke: "#1d4ed8",
        "stroke-width": 1.4,
        "stroke-dasharray": "3,2.5",
      }),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: (A_X + span.midpointX) / 2,
          y: LINE_Y - 38,
          class: "svg-region-label",
          fill: "#1d4ed8",
        },
        "Possible locations for B",
      ),
    );
  } else if (state.relation === "closer-z") {
    svg.appendChild(
      svgEl("rect", {
        x: span.midpointX,
        y: LINE_Y - 16,
        width: Z_X - span.midpointX,
        height: 32,
        fill: "rgba(15, 118, 110, 0.14)",
      }),
    );
    svg.appendChild(
      svgEl("line", {
        x1: span.midpointX,
        y1: LINE_Y,
        x2: Z_X,
        y2: LINE_Y,
        stroke: "#0f766e",
        "stroke-width": 4.8,
      }),
    );
    // Open excluded midpoint boundary
    svg.appendChild(
      svgEl("circle", {
        cx: span.midpointX,
        cy: LINE_Y,
        r: 6.5,
        fill: "#ffffff",
        stroke: "#0f766e",
        "stroke-width": 2.2,
      }),
    );
    // Open exclusion halo around Z (Difference: B is not Z)
    svg.appendChild(
      svgEl("circle", {
        cx: Z_X,
        cy: LINE_Y,
        r: 13,
        fill: "#ffffff",
        stroke: "#0f766e",
        "stroke-width": 1.4,
        "stroke-dasharray": "3,2.5",
      }),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: (span.midpointX + Z_X) / 2,
          y: LINE_Y - 38,
          class: "svg-region-label",
          fill: "#0f766e",
        },
        "Possible locations for B",
      ),
    );
  } else {
    svg.appendChild(
      svgEl("circle", {
        cx: span.midpointX,
        cy: LINE_Y,
        r: 18,
        fill: "rgba(185, 28, 28, 0.16)",
      }),
    );
    svg.appendChild(
      svgEl("circle", {
        cx: span.midpointX,
        cy: LINE_Y,
        r: 7,
        fill: "#b91c1c",
        stroke: "#ffffff",
        "stroke-width": 2.2,
      }),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: span.midpointX,
          y: LINE_Y - 28,
          class: "svg-pt-label",
          fill: "#b91c1c",
        },
        "B",
      ),
    );
    svg.appendChild(
      svgEl(
        "text",
        {
          x: span.midpointX,
          y: LINE_Y - 56,
          class: "svg-region-label",
          fill: "#b91c1c",
        },
        "Single exact location for B",
      ),
    );
  }

  const drawEndpoint = (name: "A" | "Z", x: number, color: string): void => {
    svg.appendChild(
      svgEl("circle", {
        cx: x,
        cy: LINE_Y,
        r: 8,
        fill: color,
        stroke: "#ffffff",
        "stroke-width": 2.2,
      }),
    );
    svg.appendChild(
      svgEl(
        "text",
        { x, y: LINE_Y + 32, class: "svg-pt-label", fill: color },
        name,
      ),
    );
  };

  drawEndpoint("A", A_X, "#1d4ed8");
  drawEndpoint("Z", Z_X, "#0f766e");

  const pillText =
    state.relation === "closer-a"
      ? "B is more similar to A"
      : state.relation === "closer-z"
        ? "B is more similar to Z"
        : "B is equally different from A and Z";
  const pillW = state.relation === "equal" ? 268 : 190;
  svg.appendChild(
    svgEl("rect", {
      x: 20,
      y: 18,
      width: pillW,
      height: 30,
      rx: 15,
      fill: "#f8fafc",
      stroke: "#cbd5e1",
      "stroke-width": 1.1,
    }),
  );
  svg.appendChild(
    svgEl(
      "text",
      { x: 20 + pillW / 2, y: 37.5, class: "svg-badge-text" },
      pillText,
    ),
  );

  updateReadout();
}

choiceButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    const rel = btn.dataset["rel"];
    if (rel !== "closer-a" && rel !== "equal" && rel !== "closer-z") {
      return;
    }
    state.relation = rel;
    choiceButtons.forEach((b) => {
      const active = b.dataset["rel"] === state.relation;
      b.classList.toggle("active", active);
      b.setAttribute("aria-checked", String(active));
    });
    render();
  });
});

render();
