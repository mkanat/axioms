import Mathlib.Computability.RE
import Mathlib.Data.Fintype.Basic

/-! Computability in the surrounding mathematical comparison.
All bounded tests below are actual computations on natural numbers.
No matrix or real is input to a program. -/
namespace ReasonProblem.FiniteRecord
open Classical
variable {X Y Z : Type} [Primcodable X] [Primcodable Y] [Primcodable Z]
  {P Q : X → Prop}

theorem decide_via {b : X → Bool} (h : Computable b) (e : ∀ x, b x = true ↔ P x) :
    ComputablePred P := by
  refine ⟨Classical.decPred _,h.of_eq fun x => ?_⟩
  rw [Bool.eq_iff_iff,decide_eq_true_eq,e]

theorem both (p : ComputablePred P) (q : ComputablePred Q) :
    ComputablePred (fun x => P x ∧ Q x) :=
  decide_via (Primrec.and.to_comp.comp p.decide q.decide) fun _ => by simp

theorem either (p : ComputablePred P) (q : ComputablePred Q) :
    ComputablePred (fun x => P x ∨ Q x) :=
  decide_via (Primrec.or.to_comp.comp p.decide q.decide) fun _ => by simp

theorem pull {u : Y → X} (p : ComputablePred P) (h : Computable u) :
    ComputablePred (fun y => P (u y)) :=
  decide_via (p.decide.comp h) fun _ => by simp

theorem choose {f g : X → Y} (p : ComputablePred P) (a : Computable f) (b : Computable g) :
    Computable fun x => if P x then f x else g x := by
  apply (Computable.cond p.decide a b).of_eq
  intro x
  by_cases v : P x <;> simp [v]

theorem relation {r : Y → Z → Prop} {f : X → Y} {g : X → Z}
    (a : PrimrecRel r) (b : Computable f) (c : Computable g) :
    ComputablePred fun x => r (f x) (g x) := by
  obtain ⟨d,e⟩ := a
  exact decide_via (e.to_comp.comp (b.pair c)) fun _ => by simp

theorem all_in {J : Type} (l : Finset J) {f : X → J → Prop}
    (h : ∀ j, ComputablePred (fun x => f x j)) :
    ComputablePred fun x => ∀ j ∈ l, f x j := by
  induction l using Finset.induction_on with
  | empty => exact decide_via (Computable.const true) (by simp)
  | insert j l _ ih => exact (both (h j) ih).of_eq (by simp)

theorem some_in {J : Type} (l : List J) {f : X → J → Prop}
    (h : ∀ j, ComputablePred (fun x => f x j)) :
    ComputablePred fun x => ∃ j ∈ l, f x j := by
  induction l with
  | nil => exact decide_via (Computable.const false) (by simp)
  | cons j l ih => exact (either (h j) ih).of_eq (by simp)

theorem all_below {r : X → ℕ → Prop} {b : X → ℕ}
    (bound : Computable b) (h : ComputablePred (fun y : X × ℕ => r y.1 y.2)) :
    ComputablePred fun x => ∀ i < b x, r x i := by
  let test (x : X) (v : ℕ × Bool) := v.2 && decide (r x v.1)
  have c : Computable₂ test := by
    apply Computable₂.mk
    exact Primrec.and.to_comp.comp (Computable.snd.comp Computable.snd)
      (h.decide.comp (Computable.fst.pair (Computable.fst.comp Computable.snd)))
  apply decide_via (Computable.nat_rec bound (Computable.const true) c)
  intro x
  generalize b x = n
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.forall_lt_succ_right]
    simp only [test,Bool.and_eq_true,ih,decide_eq_true_eq]

end ReasonProblem.FiniteRecord
