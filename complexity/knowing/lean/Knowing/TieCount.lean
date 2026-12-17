import Knowing.ParitySum

/-! # Halving the number of ties in expectation, with every parity constraint imposed -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V I : Type} [Fintype V] [Fintype I]

def flip (e : Pair V) : V → F := fun v => if v ∈ e.val then 1 else 0

structure Clean (U : V → I → F) : Prop where
  full : ∀ c, predict U c = 0 → c = 0
  apart : ∀ c e, predict U c ≠ flip e

variable {U : V → I → F}

theorem count_of_full (h : ∀ c, predict U c = 0 → c = 0) (b : I → F) :
    2^Fintype.card I * (fiber U b).card = 2^Fintype.card V := by
  have eq (c : I → F) : predict U c = 0 ↔ c = 0 :=
    ⟨h c, by rintro rfl; ext; simp [predict,dot]⟩
  have s := signed_fiber U b 0
  simp [eq,phase,dot] at s
  exact_mod_cast s

theorem Clean.count (h : Clean U) (b : I → F) :
    2^Fintype.card I * (fiber U b).card = 2^Fintype.card V :=
  count_of_full h.full b

theorem half_of_apart (b : I → F) (e : Pair V)
    (h : ∀ c, predict U c ≠ flip e) :
    2 * ((fiber U b).filter fun x => dot (flip e) x = 0).card = (fiber U b).card := by
  have s := signed_fiber U b (flip e)
  simp [h] at s
  have id (x : F) : phase x = 2 * (if x=0 then 1 else 0) - 1 := by
    unfold phase
    split <;> decide
  have w : (2:ℤ) * ↑((fiber U b).filter fun x => dot (flip e) x = 0).card -
      ↑(fiber U b).card = 0 := by
    simpa only [id,sum_sub_distrib,← mul_sum,← sum_filter,sum_const,
      nsmul_eq_mul,mul_one] using s
  exact_mod_cast sub_eq_zero.mp w

theorem Clean.half (h : Clean U) (b : I → F) (e : Pair V) :
    2 * ((fiber U b).filter fun x => dot (flip e) x = 0).card = (fiber U b).card :=
  half_of_apart b e fun c => h.apart c e

def tied (U : V → I → F) : Finset (Pair V) :=
  univ.filter fun e => ∀ i, dot (flip e) (fun v => U v i) = 0

def extend (U : V → I → F) (x : V → F) : V → Option I → F :=
  fun v i => Option.elim i (x v) (U v)

theorem ties_after (x : V → F) :
    tied (extend U x) = (tied U).filter fun e => dot (flip e) x = 0 := by
  ext e
  simp [tied,Option.forall,extend,and_comm]

theorem Clean.tie_total (h : Clean U) (b : I → F) :
    2 * ∑ x ∈ fiber U b, (tied (extend U x)).card =
      (fiber U b).card * (tied U).card := by
  simp only [ties_after,card_filter]
  rw [sum_comm,mul_sum]
  calc
    _ = ∑ _e ∈ tied U, (fiber U b).card := by
      refine sum_congr rfl fun e _ => ?_
      simpa only [card_filter] using h.half b e
    _ = _ := by simp [mul_comm]

end Knowing.Unnamed
