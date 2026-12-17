import Knowing.AdviceSlopes

/-! # Integer certificate for the eight phase rows and the ninth basis -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

abbrev Wire := Fin 8
abbrev Row := Fin 9
abbrev X := Fin 4
abbrev Y := Fin 16

/-- A Gaussian integer, represented by its real and imaginary parts. -/
abbrev G := ℤ × ℤ
def bar (z : G) : G := (z.1, -z.2)
def add (z w : G) : G := (z.1 + w.1, z.2 + w.2)
def times (z w : G) : G := (z.1*w.1 - z.2*w.2, z.1*w.2 + z.2*w.1)
def eight (f : Wire → G) :=
  add (add (add (f 0) (f 1)) (add (f 2) (f 3)))
    (add (add (f 4) (f 5)) (add (f 6) (f 7)))

def phases : Wire → Wire → ℕ :=
  ![![0,0,0,0,0,0,0,0],
    ![0,1,0,3,0,1,2,1],
    ![0,0,1,1,0,2,3,1],
    ![0,3,3,0,2,3,1,0],
    ![0,2,2,2,1,1,3,1],
    ![0,1,0,1,1,0,3,2],
    ![0,0,3,1,1,1,2,0],
    ![0,1,3,0,3,0,2,3]]

def root (e : ℕ) : G :=
  match e % 4 with
  | 0 => (1,0)
  | 1 => (0,1)
  | 2 => (-1,0)
  | _ => (0,-1)

def odd (x : X) : Wire := ⟨1+2*x.val,by omega⟩

def shift (x : X) (b : Wire) : Wire := Fin.ofNat 8 (b.val ^^^ (odd x).val)

def swap (u : Wire) : Wire := ![0,1,4,5,2,3,6,7] u

def dot (u v : ℕ) :=
  (u.testBit 0 && v.testBit 0) ^^ (u.testBit 1 && v.testBit 1) ^^
  (u.testBit 2 && v.testBit 2) ^^ (u.testBit 3 && v.testBit 3)

def pm (bit : Bool) : ℤ := if bit then -1 else 1

def amp (l : Row) (u b : Wire) : G :=
  if l.val = 8 then (if b = swap u then (1,0) else (0,0))
  else root (phases (Fin.ofNat 8 l.val) b + 2*(dot u.val b.val).toNat)

def weight (l : Row) : ℤ := if l.val = 8 then 1 else 8

def side (x : X) (y : Y) (b : Wire) : G :=
  eight fun l => root (phases l (shift x b) + 4 - phases l b + 2*(dot l.val y.val).toNat)

def main (x : X) (y : Y) (b : Wire) : G :=
  (pm (dot b.val (swap (odd x)).val ^^ y.val.testBit 3),0)

def target (l : Row) (u : Wire) (x : X) (y : Y) :=
  dot l.val y.val ^^ dot u.val (odd x).val

/-- Each column has one diagonal entry and one off-diagonal entry. -/
theorem geometry : ∀ x b, shift x (shift x b) = b ∧ shift x b ≠ b := by decide +kernel

theorem norm : ∀ l u,
    eight (fun b => times (amp l u b) (bar (amp l u b))) = (weight l,0) := by
  decide +kernel

theorem paired : ∀ x y b, main x y (shift x b) = (- (main x y b).1,0) ∧
    times (main x y b) (main x y b) = (1,0) ∧
    side x y (shift x b) = bar (side x y b) ∧
    times (side x y b) (bar (side x y b)) = (8,0) := by
  decide +kernel

end Knowing.AffineAdvice.Three
