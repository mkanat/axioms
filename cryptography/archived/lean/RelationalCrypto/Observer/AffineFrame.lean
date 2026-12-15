import RelationalCrypto.Observer.PositionMessage
import RelationalSpace.Finite.SegmentCopies

open RelationalSpace

namespace RelationalCrypto.AffineCollapse
open Intersections QuadraticTower

/-- Three known creations in a fixed order. Noncollinearity is verified when
interpreting them as an affine frame. -/
structure Triple (P : Type) where
  base : P
  first : P
  second : P

def Triple.map (s : Triple P) (f : P → Q) : Triple Q := ⟨f s.base, f s.first, f s.second⟩

variable {C M : Type} (A : Arithmetic C)

/-- Read the target's two coefficients in the ciphertext frame using the
same signed mark operations as the line–line intersection procedure. -/
def coefficients (s : Triple (Pair C)) (p : Pair C) : Pair C :=
  let u := delta A s.first s.base
  let v := delta A s.second s.base
  let d := delta A p s.base
  let inv := A.inv (wedge A u v)
  (A.mul (wedge A d v) inv, A.mul (wedge A u d) inv)

def placeCoefficients (s : Triple (Pair C)) (p : Pair C) :=
  atParameter A (atParameter A s.base (delta A s.first s.base) p.1)
    (delta A s.second s.base) p.2

def reconstructPoint (s : Catalog M (Pair C)) (plain cipher : Triple s.Point) (target : s.Point) :=
  let p := coefficients A (cipher.map s.address) (s.address target)
  s.insert (same A) (placeCoefficients A (plain.map s.address) p)

/-- Encode the two public creation roles of a position message as a ruler
record. Doubling and appending one mark distinguish the two extensions. -/
def wordMarks (mark : M) : List Communication.Token → List M
  | [] => [mark]
  | symbol :: rest =>
    let earlier := wordMarks mark rest
    match symbol with
    | .mark => earlier ++ earlier
    | .separator => mark :: (earlier ++ earlier)

def rulerEncoding (s : Catalog M (Pair C)) (o u x : s.Point) :=
  (Communication.PositionMessage.sendPosition A (s.address x)).map
    (fun w => copiesAlong A s o u (wordMarks s.mark w))

end RelationalCrypto.AffineCollapse
