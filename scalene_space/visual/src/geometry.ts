export type SimilarityRelation = "closer-a" | "equal" | "closer-z";
export type DRelationAZ = "any" | "closer-a" | "equal" | "closer-z";
export type DRelationAB = "any" | "closer-a" | "equal" | "closer-b";
export type DRelationBZ = "any" | "closer-b" | "equal" | "closer-z";

export interface DConstraints {
  readonly az: DRelationAZ;
  readonly ab: DRelationAB;
  readonly bz: DRelationBZ;
}

export interface SpanRange {
  readonly startX: number;
  readonly endX: number;
  readonly midpointX: number;
}

export interface Interval1D {
  readonly start: number;
  readonly end: number;
  readonly startClosed: boolean;
  readonly endClosed: boolean;
}

export interface UnionRange2D {
  readonly left: boolean;
  readonly midline: boolean;
  readonly right: boolean;
}

export type DSolution =
  | {
      readonly status: "contradiction";
      readonly reason: string;
    }
  | {
      readonly status: "ok";
      readonly dimension: "1d";
      readonly intervals: readonly Interval1D[];
      readonly points: readonly number[];
    }
  | {
      readonly status: "ok";
      readonly dimension: "2d";
      readonly regions: UnionRange2D;
    };

/**
 * Half-height of the unit vesica piscis (A at (0,0), Z at (1,0)):
 * sqrt(3) / 2.
 */
export const LENS_HALF_HEIGHT = Math.sqrt(3) / 2;

export function computeSpanRange(aX: number, zX: number): SpanRange {
  return {
    startX: Math.min(aX, zX),
    endX: Math.max(aX, zX),
    midpointX: (aX + zX) / 2,
  };
}

/**
 * Each of the 13 total preorders of (DA, DB, DZ), represented by relative
 * ranks (smaller rank = smaller difference / more similar).
 */
interface Preorder {
  readonly id: PreorderId;
  readonly rA: number;
  readonly rB: number;
  readonly rZ: number;
}

type PreorderId =
  | "A=B=Z"
  | "A=B<Z"
  | "A=Z<B"
  | "B=Z<A"
  | "A<B=Z"
  | "B<A=Z"
  | "Z<A=B"
  | "A<B<Z"
  | "A<Z<B"
  | "B<A<Z"
  | "B<Z<A"
  | "Z<A<B"
  | "Z<B<A";

const ALL_PREORDERS: readonly Preorder[] = [
  { id: "A=B=Z", rA: 0, rB: 0, rZ: 0 },
  { id: "A=B<Z", rA: 0, rB: 0, rZ: 1 },
  { id: "A=Z<B", rA: 0, rB: 1, rZ: 0 },
  { id: "B=Z<A", rA: 1, rB: 0, rZ: 0 },
  { id: "A<B=Z", rA: 0, rB: 1, rZ: 1 },
  { id: "B<A=Z", rA: 1, rB: 0, rZ: 1 },
  { id: "Z<A=B", rA: 1, rB: 1, rZ: 0 },
  { id: "A<B<Z", rA: 0, rB: 1, rZ: 2 },
  { id: "A<Z<B", rA: 0, rB: 2, rZ: 1 },
  { id: "B<A<Z", rA: 1, rB: 0, rZ: 2 },
  { id: "B<Z<A", rA: 2, rB: 0, rZ: 1 },
  { id: "Z<A<B", rA: 1, rB: 2, rZ: 0 },
  { id: "Z<B<A", rA: 2, rB: 1, rZ: 0 },
];

function matchesAZ(p: Preorder, az: DRelationAZ): boolean {
  switch (az) {
    case "any":
      return true;
    case "closer-a":
      return p.rA < p.rZ;
    case "equal":
      return p.rA === p.rZ;
    case "closer-z":
      return p.rZ < p.rA;
  }
}

function matchesAB(p: Preorder, ab: DRelationAB): boolean {
  switch (ab) {
    case "any":
      return true;
    case "closer-a":
      return p.rA < p.rB;
    case "equal":
      return p.rA === p.rB;
    case "closer-b":
      return p.rB < p.rA;
  }
}

function matchesBZ(p: Preorder, bz: DRelationBZ): boolean {
  switch (bz) {
    case "any":
      return true;
    case "closer-b":
      return p.rB < p.rZ;
    case "equal":
      return p.rB === p.rZ;
    case "closer-z":
      return p.rZ < p.rB;
  }
}

function matchingPreorders(constraints: DConstraints): readonly Preorder[] {
  return ALL_PREORDERS.filter(
    (p) =>
      matchesAZ(p, constraints.az) &&
      matchesAB(p, constraints.ab) &&
      matchesBZ(p, constraints.bz),
  );
}

function openInterval(start: number, end: number): Interval1D {
  return { start, end, startClosed: false, endClosed: false };
}

function singlePoint(x: number): Interval1D {
  return { start: x, end: x, startClosed: true, endClosed: true };
}

function mirrorPiece(piece: Interval1D): Interval1D {
  return {
    start: 1 - piece.end,
    end: 1 - piece.start,
    startClosed: piece.endClosed,
    endClosed: piece.startClosed,
  };
}

function swapAZPreorderId(id: PreorderId): PreorderId {
  switch (id) {
    case "A=B=Z":
      return "A=B=Z";
    case "A=B<Z":
      return "B=Z<A";
    case "A=Z<B":
      return "A=Z<B";
    case "B=Z<A":
      return "A=B<Z";
    case "A<B=Z":
      return "Z<A=B";
    case "B<A=Z":
      return "B<A=Z";
    case "Z<A=B":
      return "A<B=Z";
    case "A<B<Z":
      return "Z<B<A";
    case "A<Z<B":
      return "Z<A<B";
    case "B<A<Z":
      return "B<Z<A";
    case "B<Z<A":
      return "B<A<Z";
    case "Z<A<B":
      return "A<Z<B";
    case "Z<B<A":
      return "A<B<Z";
  }
}

/**
 * Exact 1D union range of D on (0, 1) for a single total preorder and a given
 * B relation, assuming A = 0, Z = 1, and B in B's allowed 1D domain.
 */
function union1DForPreorder(
  bRel: SimilarityRelation,
  id: PreorderId,
): Interval1D | null {
  if (bRel === "closer-z") {
    const mirrored = union1DForPreorder("closer-a", swapAZPreorderId(id));
    return mirrored === null ? null : mirrorPiece(mirrored);
  }

  if (bRel === "equal") {
    switch (id) {
      case "A<B<Z":
        return openInterval(0, 0.25);
      case "A=B<Z":
        return singlePoint(0.25);
      case "B<A<Z":
        return openInterval(0.25, 0.5);
      case "B<Z<A":
        return openInterval(0.5, 0.75);
      case "B=Z<A":
        return singlePoint(0.75);
      case "Z<B<A":
        return openInterval(0.75, 1);
      case "A=B=Z":
      case "A=Z<B":
      case "B<A=Z":
      case "A<B=Z":
      case "Z<A=B":
      case "A<Z<B":
      case "Z<A<B":
        return null;
    }
  }

  // bRel === "closer-a": B ranges over (0, 0.5)
  switch (id) {
    case "A<B<Z":
      return openInterval(0, 0.25);
    case "A=B<Z":
      return openInterval(0, 0.25);
    case "B<A<Z":
      return openInterval(0, 0.5);
    case "B<A=Z":
      return singlePoint(0.5);
    case "B<Z<A":
      return openInterval(0.5, 0.75);
    case "B=Z<A":
      return openInterval(0.5, 0.75);
    case "Z<B<A":
      return openInterval(0.5, 1);
    case "A=B=Z":
    case "A=Z<B":
    case "A<B=Z":
    case "Z<A=B":
    case "A<Z<B":
    case "Z<A<B":
      return null;
  }
}

function normalize1D(rawPieces: readonly Interval1D[]): {
  readonly intervals: readonly Interval1D[];
  readonly points: readonly number[];
} {
  if (rawPieces.length === 0) {
    return { intervals: [], points: [] };
  }

  const sorted = [...rawPieces].sort((a, b) => {
    if (a.start !== b.start) {
      return a.start - b.start;
    }
    if (a.startClosed !== b.startClosed) {
      return a.startClosed ? -1 : 1;
    }
    if (a.end !== b.end) {
      return a.end - b.end;
    }
    if (a.endClosed !== b.endClosed) {
      return a.endClosed ? 1 : -1;
    }
    return 0;
  });

  const merged: Interval1D[] = [];
  for (const curr of sorted) {
    const last = merged[merged.length - 1];
    if (last === undefined) {
      merged.push(curr);
      continue;
    }
    const overlaps =
      curr.start < last.end ||
      (curr.start === last.end && (last.endClosed || curr.startClosed));
    if (!overlaps) {
      merged.push(curr);
      continue;
    }

    const startClosed =
      curr.start === last.start
        ? last.startClosed || curr.startClosed
        : last.startClosed;
    let end = last.end;
    let endClosed = last.endClosed;
    if (curr.end > last.end) {
      end = curr.end;
      endClosed = curr.endClosed;
    } else if (curr.end === last.end) {
      endClosed = last.endClosed || curr.endClosed;
    }

    merged[merged.length - 1] = {
      start: last.start,
      end,
      startClosed,
      endClosed,
    };
  }

  const intervals: Interval1D[] = [];
  const points: number[] = [];
  for (const piece of merged) {
    if (piece.start === piece.end) {
      points.push(piece.start);
    } else {
      intervals.push(piece);
    }
  }
  return { intervals, points };
}

function describeAB(ab: DRelationAB): string {
  switch (ab) {
    case "any":
      return "";
    case "closer-a":
      return "more similar to A than to B";
    case "equal":
      return "equally different from A and B";
    case "closer-b":
      return "more similar to B than to A";
  }
}

function describeBZ(bz: DRelationBZ): string {
  switch (bz) {
    case "any":
      return "";
    case "closer-b":
      return "more similar to B than to Z";
    case "equal":
      return "equally different from B and Z";
    case "closer-z":
      return "more similar to Z than to B";
  }
}

function describeAZ(az: DRelationAZ): string {
  switch (az) {
    case "any":
      return "";
    case "closer-a":
      return "more similar to A than to Z";
    case "equal":
      return "equally different from A and Z";
    case "closer-z":
      return "more similar to Z than to A";
  }
}

function explainContradiction(c: DConstraints): string {
  return `D cannot simultaneously be ${describeAB(c.ab)}, ${describeBZ(c.bz)}, and ${describeAZ(c.az)}.`;
}

/**
 * Solves for the exact true union range of Point D, automatically collapsing
 * to 1D whenever any 1D realization exists and expanding to the bounded 2D
 * vesica piscis only when 1D is impossible.
 */
export function solveD(
  bRel: SimilarityRelation,
  constraints: DConstraints,
): DSolution {
  const preorders = matchingPreorders(constraints);
  if (preorders.length === 0) {
    return {
      status: "contradiction",
      reason: explainContradiction(constraints),
    };
  }

  const raw1D: Interval1D[] = [];
  for (const p of preorders) {
    const piece = union1DForPreorder(bRel, p.id);
    if (piece !== null) {
      raw1D.push(piece);
    }
  }

  if (raw1D.length > 0) {
    const { intervals, points } = normalize1D(raw1D);
    return {
      status: "ok",
      dimension: "1d",
      intervals,
      points,
    };
  }

  // No 1D realization exists; every remaining preorder is realizable in 2D
  // inside the bounded vesica piscis lens, partitioning cleanly by (DA vs DZ).
  let left = false;
  let midline = false;
  let right = false;
  for (const p of preorders) {
    if (p.rA < p.rZ) {
      left = true;
    } else if (p.rA === p.rZ) {
      midline = true;
    } else {
      right = true;
    }
  }

  return {
    status: "ok",
    dimension: "2d",
    regions: { left, midline, right },
  };
}
