import Knowing.HundredVertices
import Knowing.CompletionCount

/-! # Summing a binary character over an affine fiber -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

def phase (x : F) : ℤ := if x=0 then 1 else -1

theorem phase_add (x y : F) : phase (x+y) = phase x * phase y :=
  (show ∀ a b : F, phase (a+b) = phase a * phase b by unfold phase; decide) x y

theorem neutral (x y : F) : x+y=0 ↔ x=y :=
  (show ∀ a b : F, a+b=0 ↔ a=b by decide) x y

variable {V I : Type} [Fintype V] [Fintype I]

def dot (a x : V → F) : F := ∑ i, x i * a i

theorem dot_add (a b x : V → F) : dot (a+b) x = dot a x + dot b x := by
  simp [dot,mul_add,sum_add_distrib]

theorem dot_swap (a x : V → F) : dot a x = dot x a :=
  sum_congr rfl fun _ _ => mul_comm _ _

theorem cancel_character (a : V → F) :
    ∑ x, phase (dot a x) = if a = 0 then (2:ℤ)^Fintype.card V else 0 := by
  by_cases h : a=0
  · simp [h,dot,phase,F,ZMod.card]
  rw [ite_eq_right h]
  obtain ⟨i,hi⟩ := Function.ne_iff.mp h
  let z : V → F := fun j => if i=j then 1 else 0
  have one : phase (dot a z) = -1 := by simpa [dot,z,phase] using hi
  have hsum := Equiv.sum_comp (Equiv.addRight z) (fun x => phase (dot a x))
  have row (x : V → F) : phase (dot a (x+z)) = -phase (dot a x) := by
    rw [dot_swap,dot_add,dot_swap x,dot_swap z,phase_add,one,mul_neg_one]
  simp only [Equiv.coe_addRight,row,sum_neg_distrib] at hsum
  omega

def predict (U : V → I → F) (c : I → F) : V → F := fun v => dot (U v) c

theorem transpose_dot (U : V → I → F) (c : I → F) (x : V → F) :
    dot (evaluate U x) c = dot (predict U c) x := by
  unfold predict evaluate dot
  simp only [mul_sum]
  rw [sum_comm]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring

def fiber (U : V → I → F) (b : I → F) := univ.filter fun x => evaluate U x = b

/-- The exact signed sum on a fiber only sees representations
of the requested character by a combination of old columns. -/
theorem signed_fiber (U : V → I → F) (b : I → F) (e : V → F) :
    (2:ℤ)^Fintype.card I * (∑ x ∈ fiber U b, phase (dot e x)) =
    ∑ c : I → F, (if predict U c = e then phase (dot b c) * 2^Fintype.card V else 0) := by
  calc
    _ = ∑ x, ∑ c : I → F, phase (dot (evaluate U x + b) c) * phase (dot e x) := by
      unfold fiber
      simp only [sum_filter,mul_sum,← sum_mul,cancel_character,show
        ∀ a b : I → F, a+b=0 ↔ a=b from fun a b => by
          simp [funext_iff,neutral]]
      exact sum_congr rfl fun x _ => by split <;> simp
    _ = _ := by
      rw [sum_comm]
      apply sum_congr rfl
      intro c _
      simp only [dot_add,transpose_dot,phase_add]
      have step (x : V → F) :
          phase (dot (predict U c) x) * phase (dot b c) * phase (dot e x) =
          phase (dot b c) * phase (dot (predict U c + e) x) := by
        rw [dot_add, phase_add]
        ring
      simp only [step,←mul_sum,cancel_character]
      simp only [show predict U c + e=0 ↔ predict U c=e by simp [funext_iff,neutral]]
      split <;> simp

end Knowing.Unnamed
