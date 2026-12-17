import Knowing.ThirdTable

/-! # The 36 slopes on six coordinates and their extensions -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

def sixMask (l : Row) (k : X) : Masks 6 :=
  ![k.val.testBit 0,k.val.testBit 1,l.val.testBit 0,l.val.testBit 1,
    l.val.testBit 2,l.val.testBit 3]

def first (q : Masks 6) : X := Fin.ofNat 4 ((q 0).toNat + 2*(q 1).toNat)
def last (q : Masks 6) : Y :=
  Fin.ofNat 16 ((q 2).toNat + 2*(q 3).toNat + 4*(q 4).toNat + 8*(q 5).toNat)

def pack (k : X) (s : Bool) : Wire := Fin.ofNat 8 (s.toNat + 2*k.val)

theorem unpacks : ∀ l k, first (sixMask l k) = k ∧ (last (sixMask l k)).val = l.val := by
  decide +kernel

set_option maxHeartbeats 1400000 in
theorem six : ∀ l k s a b c d e f,
    target l (pack k s) (first ![a,b,c,d,e,f]) (last ![a,b,c,d,e,f]) =
    affine (sixMask l k) s ![a,b,c,d,e,f] := by
  simp only [affine,parity,dotProduct,Fin.sum_univ_succ,Finset.univ_eq_empty,Finset.sum_empty]
  decide +kernel

theorem six_bits (l : Row) (k : X) (s : Bool) (q : Masks 6) :
    target l (pack k s) (first q) (last q) = affine (sixMask l k) s q := by
  have e : q = ![q 0,q 1,q 2,q 3,q 4,q 5] := by
    funext j
    fin_cases j <;> rfl
  rw [e]
  exact six _ _ _ _ _ _ _ _ _

variable {r : ℕ}
abbrev Key (r : ℕ) := Masks r × Row × X

def slope (w : Key r) : Masks (r+6) := Fin.append w.1 (sixMask w.2.1 w.2.2)
def left (q : Masks (r+6)) : Masks r := fun i => q (Fin.castAdd 6 i)
def right (q : Masks (r+6)) : Masks 6 := fun i => q (Fin.natAdd r i)

theorem injective : Function.Injective (slope (r:=r)) := by
  intro v w e
  have e₁ : v.1 = w.1 := by
    funext i
    simpa [slope] using congrFun e (Fin.castAdd 6 i)
  have e₂ : sixMask v.2.1 v.2.2 = sixMask w.2.1 w.2.2 := by
    funext i
    simpa [slope] using congrFun e (Fin.natAdd r i)
  apply Prod.ext e₁
  apply Prod.ext
  · apply Fin.ext
    rw [←(unpacks v.2.1 v.2.2).2,e₂,(unpacks _ _).2]
  rw [←(unpacks v.2.1 v.2.2).1,e₂,(unpacks _ _).1]

def allowed (r : ℕ) := univ.image (slope (r:=r))

theorem count (r : ℕ) : (allowed r).card = 2^r * (9*4) := by
  rw [allowed,card_image_of_injective _ injective,card_univ]
  simp [Key,Masks,Row,X]

theorem split (w : Key r) (s : Bool) (q : Masks (r+6)) :
    affine (slope w) s q = (parity w.1 (left q) ^^
      target w.2.1 (pack w.2.2 s) (first (right q)) (last (right q))) := by
  rw [six_bits]
  simp only [affine,parity,dotProduct,slope,Fin.sum_univ_add,Fin.append_left,
    Fin.append_right,left,right]
  change (s ^^ (parity w.1 (left q) + parity (sixMask w.2.1 w.2.2) (right q))) =
    (parity w.1 (left q) ^^ (s ^^ parity (sixMask w.2.1 w.2.2) (right q)))
  cases s <;> cases parity w.1 (left q) <;> cases parity (sixMask w.2.1 w.2.2) (right q) <;>
    decide

end Knowing.AffineAdvice.Three
