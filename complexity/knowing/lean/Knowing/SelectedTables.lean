import Knowing.BalancedChallenge
import Knowing.FiniteClock

/-! # One fixed family has a fast predictor exactly when the events stop -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

open Nat.Partrec

variable {I X : Type}

/-- If a predictor is right on both polarities throughout a list, its
score would be the largest possible. -/
theorem every_pair (f : X → I → Bool → Bool) (i : I) (a : List (X × Bool))
    (all : ∀ x d, (x,d) ∈ a → f x i false = d ∧ f x i true = !d) :
    correct f i a = 2 * (a.length : ℤ) := by
  induction a with
  | nil => simp [correct]
  | cons u a ih =>
    obtain ⟨x,d⟩ := u
    obtain ⟨e,h⟩ := all x d (by simp)
    have tail := ih fun y b hy => all y b (List.mem_cons_of_mem _ hy)
    change hits (f x i) d + correct f i a = _
    simp only [hits,e,h,↓reduceIte,tail,List.length_cons,Nat.cast_add,Nat.cast_one]
    omega

theorem error [Fintype I] (f : X → I → Bool → Bool) (xs : List X)
    (larger : Fintype.card I < xs.length) (i : I) :
    ¬∀ x d, (x,d) ∈ table f xs → f x i false = d ∧ f x i true = !d := by
  intro ok
  have h := balanced f xs i
  have len : (table f xs).length = xs.length := by
    simpa using congrArg List.length (rows f xs)
  rw [every_pair f i _ ok,len] at h
  have gap : (Fintype.card I : ℤ) < xs.length := by exact_mod_cast larger
  have pos : 0 < (xs.length : ℤ) := by omega
  nlinarith [mul_lt_mul_of_pos_left gap pos]

/-- A common set of input rows and increasingly many programs tried at
each length. This data can be fixed before choosing the activity test. -/
structure Panel where
  inputs : ℕ → List ℕ
  number : ℕ → ℕ
  predict : ℕ → ℕ → ℕ → Bool → Bool
  many : ∀ m, number m < (inputs m).length
  tested : ∀ i, ∃ s, ∀ m ≥ s, i < number m
  copy : ∀ m x b, predict 0 m x b = b

namespace Panel
variable (P : Panel)

def trial (m : ℕ) (x : ℕ) (i : Fin (P.number m)) := P.predict i.val m x

/-- Agreement on all pairs from some length onward. On inactive
lengths the response is simply the final bit. -/
def easy (active : ℕ → Prop) :=
  ∃ i lo, ∀ m ≥ lo, ∀ x d, (x,d) ∈ table (P.trial m) (P.inputs m) →
    let a := if active m then d else false
    P.predict i m x false = a ∧ P.predict i m x true = !a

theorem criterion (active : ℕ → Prop) : P.easy active ↔ ¬often active := by
  constructor
  · rintro ⟨i,lo,h⟩ inf
    obtain ⟨s,big⟩ := P.tested i
    obtain ⟨m,hm,on⟩ := inf (s+lo)
    let j : Fin (P.number m) := ⟨i,big m (by omega)⟩
    apply error (P.trial m) (P.inputs m) (by simpa using P.many m) j
    intro x d mem
    simpa only [trial,j,on,↓reduceIte] using h m (by omega) x d mem
  intro finite
  unfold often at finite
  push Not at finite
  obtain ⟨lo,off⟩ := finite
  refine ⟨0,lo,?_⟩
  intro m hm x d _
  simp [off m hm,P.copy]

theorem machine (c : Code) : P.easy (event (halted c)) ↔
    ¬∀ x, ∃ y, y ∈ Code.eval c x := by rw [P.criterion,halts_everywhere]

theorem sparse (L : Verified) (pr : Primrec L.machine) :
    PrimrecPred (event L.ready) ∧ ¬P.easy (event L.ready) ∧
      ∀ i lo, ∃ k ≥ lo, ∃ y ∈ Code.eval (L.machine i) k, ¬L.ready k y := by
  obtain ⟨test,inf,late⟩ := L.beyond pr
  rw [P.criterion]
  exact ⟨test,not_not.mpr inf,late⟩

end Panel

end Knowing.Provability
