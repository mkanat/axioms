import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith

/-! # A circuit tested by strict homogeneous inequalities

The record receives only positive activations. Their total weight is fixed.
A missing bit is detected by the contribution of the *other* activated bits.
Nodes may have arbitrarily many consumers.
-/

noncomputable section
namespace Knowing.Activate
open Finset
open scoped Classical

inductive Op (I V : Type) where
  | const (b : Bool)
  | pos (i : I)
  | neg (i : I)
  | both (a b : V)
  | either (a b : V)

variable {I V : Type}

def below (d : V → ℕ) (k : ℕ) : Op I V → Prop
  | .both a b | .either a b => d a < k ∧ d b < k
  | _ => True

def semantics (A : Finset I) (f : V → Prop) : Op I V → Prop
  | .const b => b = true
  | .pos i => i ∈ A
  | .neg i => i ∉ A
  | .both a b => f a ∧ f b
  | .either a b => f a ∨ f b

structure Circuit (I V : Type) where
  op : V → Op I V
  depth : V → ℕ
  order : ∀ v, below depth (depth v) (op v)

variable [Fintype I] [DecidableEq I] (w : I → ℕ)

def sumScore (u : I → ℝ) : ℝ := ∑ i, (w i:ℝ) * u i

/-- Only the charges at activated inputs depend on the request. -/
def rule (n : ℕ) (s : ℝ) (u : I → ℝ) (z : V → ℝ) (r : ℝ) : Op I V → Prop
  | .const true => 0 < r
  | .const false => -s < r
  | .pos i => u i - s < r
  | .neg i => sumScore w u - w i * u i - n*s < r
  | .both a b => z a + z b < r
  | .either a b => z a < r ∧ z b < r

def feasible (n : ℕ) (C : Circuit I V) (v : V) (A : Finset I) :=
  ∃ (s : ℝ) (u : I → ℝ) (z : V → ℝ),
    0 < s ∧ (∀ i, 0 < u i) ∧ (∀ i ∈ A, s < u i) ∧
    (∀ j, rule w n s u z (z j) (C.op j)) ∧ z v < 0

variable {w} {n : ℕ} {C : Circuit I V} {A : Finset I} {f : V → Prop}

theorem others (total : ∑ i ∈ A, w i = n)
    {s : ℝ} {u : I → ℝ} (pos : ∀ i, 0 < u i) (act : ∀ i ∈ A, s < u i)
    {i : I} (hi : i ∉ A) : (n:ℝ)*s ≤ sumScore w u - w i * u i := by
  rw [sumScore, ← sum_erase_eq_sub (mem_univ i)]
  calc
    (n:ℝ)*s = ∑ j ∈ A, (w j:ℝ)*s := by rw [← total]; simp [sum_mul]
    _ ≤ ∑ j ∈ A, (w j:ℝ)*u j := sum_le_sum fun j hj =>
      mul_le_mul_of_nonneg_left (act j hj).le (Nat.cast_nonneg _)
    _ ≤ _ := sum_le_sum_of_subset_of_nonneg
      (fun j hj => mem_erase.mpr ⟨fun e : j = i => hi (e ▸ hj),mem_univ _⟩)
      (fun j _ _ => mul_nonneg (Nat.cast_nonneg _) (pos j).le)

theorem sound (total : ∑ i ∈ A, w i = n)
    (ok : ∀ j, f j ↔ semantics A f (C.op j)) {v : V}
    (h : feasible w n C v A) : ¬f v := by
  obtain ⟨s,u,z,_,pos,act,h,neg⟩ := h
  suffices forces : ∀ j, f j → 0 < z j from fun t => (not_lt_of_ge neg.le) (forces v t)
  intro j
  induction j using WellFounded.induction (measure C.depth).wf with
  | h j ih =>
    have e := (ok j).mp
    have step := h j
    have d := C.order j
    cases eq : C.op j with
    | const b =>
      intro t
      have good := e t
      cases b <;> simp [eq,semantics,rule] at good step
      exact step
    | pos i =>
      simp [eq,semantics,rule] at e step
      exact fun t => lt_trans (sub_pos.mpr (act i (e t))) step
    | neg i =>
      simp only [eq,semantics,rule] at e step
      exact fun t => lt_of_le_of_lt (sub_nonneg.mpr (others total pos act (e t))) step
    | both a b =>
      simp only [eq,semantics,rule,below] at e step d
      intro t
      exact lt_trans (add_pos (ih a d.1 (e t).1) (ih b d.2 (e t).2)) step
    | either a b =>
      simp only [eq,semantics,rule,below] at e step d
      intro t
      exact (e t).elim (fun ha => lt_trans (ih a d.1 ha) step.1)
        (fun hb => lt_trans (ih b d.2 hb) step.2)

end Knowing.Activate
