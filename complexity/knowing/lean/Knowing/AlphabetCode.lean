import Knowing.FragmentSize
import Knowing.CliqueCost

/-! # Linking the additive verifier to the library's exact enumeration of the field -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Module Cslib.Circuits.Monotone.RealWPluck
variable {l : ℕ} {J : Type}

def binary (l : ℕ) : Alphabet l ≃ₗ[Bit] Color (hrBits 2 l) :=
  LinearEquiv.ofFinrankEq _ _ (by
    unfold Alphabet Color Bit
    rw [finrank_fintype_fun_eq_card,Fintype.card_fin,GaloisField.finrank 2 (by unfold hrBits; omega)])

def atRow (big : 10 ≤ l) : Column l ↪ Alphabet l where
  toFun i := letter l (hrColElem 2 l i)
  inj' := by
    intro i j e
    have bound : hrCol 2 l < hrQ 2 l := hrCol_lt_hrQ (by decide) big
    have eq := congrArg Fin.val ((letter l).injective e)
    simp only [hrColElem,Nat.mod_eq_of_lt (i.isLt.trans bound),Nat.mod_eq_of_lt (j.isLt.trans bound)] at eq
    exact Fin.ext eq

def askAt (big : 10 ≤ l) (i : Alphabet l) (bits : Color (hrBits 2 l)) :=
  question (atRow big) i ((binary l).symm bits)

set_option maxHeartbeats 1200000 in
theorem correct (big : 10 ≤ l)
    {a : Net (Port (Alphabet l) (hrBits 2 l)) J}
    (ok : ∀ y : Alphabet l → Alphabet l,
      a.accept (encode (binary l) y) ↔ Low (hrD 2 l) y) :
    test a (askAt big) = Hard l := by
  funext x
  apply propext
  rw [Hard,hits big]
  constructor
  · rintro ⟨bits,valid,h⟩
    let y (i) := (binary l).symm (bits i)
    have eq : encode (binary l) y = (fun p => bits p.1 p.2) := by
      funext p
      simp [encode,y]
    rw [← eq,ok,coefficients] at valid
    obtain ⟨c,hc⟩ := valid
    let P : Vector l := fun j => (letter l).symm (c j)
    refine ⟨P,fun i => ?_⟩
    have e : hrPolyEval 2 l P (hrColElem 2 l i) = (letter l).symm (y (atRow big i)) := by
      rw [hc]
      change (letter l).symm (∑ j, letter l (P j) * (atRow big i)^j.val) = _
      simp [P]
    rw [e]
    exact h (atRow big i) i rfl
  rintro ⟨P,h⟩
  let y (i : Alphabet l) := ∑ j, letter l (P j) * i^j.val
  refine ⟨fun i => binary l (y i),(ok y).mpr ((coefficients ..).mpr
    ⟨fun j => letter l (P j),fun _ => rfl⟩),?_⟩
  rintro _ i rfl
  rw [LinearEquiv.symm_apply_apply]
  exact h i

end Knowing.Packing.Split
