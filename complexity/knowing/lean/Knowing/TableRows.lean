import Knowing.GridPolynomial
import Knowing.LogicLift

/-! # Reading the library's padded Harnik–Raz instance -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

abbrev Alphabet (l : ℕ) := GaloisField 2 (hrBits 2 l)
abbrev Column (l : ℕ) := Fin (hrCol 2 l)
abbrev Symbol (l : ℕ) := Fin (hrQ 2 l)
abbrev Vector (l : ℕ) := Fin (hrD 2 l) → Symbol l

variable {l : ℕ} {I : Type}
def letter (l : ℕ) : Symbol l ≃ Alphabet l :=
  gf2Equiv (hrBits 2 l) (by unfold hrBits; omega)

def location (c : Column l) (a : Symbol l) : Fin (hrN 2 l) :=
  ⟨c.val * hrQ 2 l + a.val,by
    have u := Nat.mul_le_mul_right (hrQ 2 l) c.isLt
    change (c.val+1)*_ ≤ _ at u
    rw [Nat.add_mul,one_mul] at u
    exact lt_of_lt_of_le (Nat.add_lt_add_left a.isLt _) u⟩

theorem hits (big : 10 ≤ l) (x : Subsets (hrN 2 l)) :
    harnikRazFn 2 (hrN 2 l) x ↔
    ∃ P : Vector l, ∀ i, location i (hrPolyEval 2 l P (hrColElem 2 l i)) ∈ x := by
  have le := hrN_mono_from (k:=2) (by decide) (ℓ₁:=10) (by decide) big
  rw [harnikRazFn,ite_eq_left ⟨le_rfl,le⟩,hrEll_hrN (by decide) (by exact big)]
  refine exists_congr fun P => ⟨?_,?_⟩
  · intro h i
    exact h (mem_filter.mpr ⟨mem_univ _,i,_,mem_image.mpr ⟨i,mem_univ _,rfl⟩,rfl⟩)
  intro h j mem
  obtain ⟨i,a,m,e⟩ := (mem_filter.mp mem).2
  obtain ⟨c,_,eq⟩ := mem_image.mp m
  obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
  rw [← show location c (hrPolyEval 2 l P (hrColElem 2 l c)) = j from Fin.ext e]
  exact h _

variable (rows : Column l ↪ I)
def question (i : I) (y : Alphabet l) : Signal (Subsets (hrN 2 l)) :=
  fun x => ∀ c, rows c = i → location c ((letter l).symm y) ∈ x

theorem question_bit (i : I) (y : Alphabet l) : question rows i y ∈ bits (hrN 2 l) := by
  by_cases used : ∃ c, rows c = i
  · obtain ⟨c,rfl⟩ := used
    exact .inr ⟨location c ((letter l).symm y),funext fun x =>
      propext ⟨fun h => h c rfl,fun h u e => by rw [rows.injective e]; exact h⟩⟩
  exact .inl ⟨True,funext fun x => propext
    ⟨fun _ => trivial,fun _ c e => False.elim (used ⟨c,e⟩)⟩⟩

def sample : I → Alphabet l :=
  Function.extend rows (fun i => letter l (hrColElem 2 l i)) (fun _ => 0)

theorem values (P : Vector l) (i : Column l) :
    (letter l).symm (evaluate (sample rows) (fun j => letter l (P j)) (rows i)) =
      hrPolyEval 2 l P (hrColElem 2 l i) := by
  unfold evaluate sample
  rw [rows.injective.extend_apply]
  rfl


theorem table_eq {L J B : ℕ} (pos : I ↪ Fin J × Fin B)
    (block : Fin (hrD 2 l) ↪ Fin L × Fin B) (big : 10 ≤ l)
    (lpos : 0 < L) (jpos : 0 < J) :
    (polynomial pos block (sample rows)).test (question rows) =
      harnikRazFn 2 (hrN 2 l) := by
  funext x
  apply propext
  rw [hits big]
  constructor
  · rintro ⟨a,yes,ok⟩
    obtain ⟨Q,rfl⟩ := (polynomial_iff _ _ _ lpos jpos _).mp yes
    let P : Vector l := fun j => (letter l).symm (Q j)
    have eq : (fun j => letter l (P j)) = Q := by funext j; simp [P]
    refine ⟨P,fun i => ?_⟩
    rw [← values rows P i,eq]
    exact ok (rows i) i rfl
  rintro ⟨P,h⟩
  let Q := fun j => letter l (P j)
  refine ⟨evaluate (sample rows) Q,(polynomial_iff _ _ _ lpos jpos _).mpr ⟨Q,rfl⟩,?_⟩
  rintro _ i rfl
  unfold Q
  rw [values]
  exact h _

end Knowing.Packing
