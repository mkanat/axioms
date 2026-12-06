export type SimilarityRelation = "closer-a" | "equal" | "closer-z";

export interface SpanRange {
  readonly startX: number;
  readonly endX: number;
  readonly midpointX: number;
}

export function computeSpanRange(aX: number, zX: number): SpanRange {
  return {
    startX: Math.min(aX, zX),
    endX: Math.max(aX, zX),
    midpointX: (aX + zX) / 2,
  };
}
