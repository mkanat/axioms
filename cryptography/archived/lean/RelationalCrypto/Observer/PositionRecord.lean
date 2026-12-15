import RelationalSpace.Constructible.IntersectionSteps

/-! Finite position descriptions relative to the ordered equilateral seed. A
recipient can read one in its own catalog, including after private constructions. -/
open RelationalSpace

namespace RelationalCrypto.Communication
open Intersections QuadraticTower

/-- Each extension introduces a positive square root of an earlier record.
The final two entries specify the position along the two frame directions. -/
inductive Description : Type → Type 1 where
  | point {D : Type} (p : Pair D) : Description D
  | radical {D : Type} (r : D) (rest : Description (D × D)) : Description D

def markSum {C M : Type} (A : Arithmetic C) : List M → C
  | [] => A.zero
  | _ :: xs => A.add A.one (markSum A xs)

def readMarks {C M : Type} (A : Arithmetic C) (r : RatioPlane.Record M) : C :=
  A.mul (sub A (markSum A r.positive) (markSum A r.negative)) (A.inv (markSum A r.denominator))

structure Copy {M C : Type} (s : Catalog M (Pair C)) where
  Coeff : Type
  ops : Arithmetic Coeff
  catalog : Catalog M (Pair Coeff)
  old : s.Point → catalog.Point
  point : catalog.Point

def replay {M : Type} {D : Type} : Description D → {C : Type} → (A : Arithmetic C) →
    (s : Catalog M (Pair C)) → (D → C) → Option (Copy s)
  | .point p, _, A, s, read =>
    let out := s.insert (same A) (read p.1, read p.2)
    some ⟨_,A,out.stage,out.old,out.point⟩
  | .radical r rest, _, A, s, read =>
    let q := read r
    if A.pos q then do
      let out ← replay rest (adjoin A q) (s.map (lift A)) (fun z => (read z.1, read z.2))
      return ⟨out.Coeff,out.ops,out.catalog,out.old,out.point⟩
    else none

end RelationalCrypto.Communication
