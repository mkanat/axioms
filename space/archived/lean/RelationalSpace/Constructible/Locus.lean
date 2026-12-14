/-! A line or circle specified by the identities of held creations. -/

namespace RelationalSpace.Intersections

inductive Locus (P : Type) where
  | line (a b : P)
  | circle (center u v : P)

def Locus.map (f : P → Q) : Locus P → Locus Q
  | .line a b => .line (f a) (f b)
  | .circle o u v => .circle (f o) (f u) (f v)

end RelationalSpace.Intersections
