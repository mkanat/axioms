import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Finset.Max
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Group.Action.Defs
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # One possible mark and fixed answers everywhere else -/

noncomputable section
namespace Knowing.Marker
open Finset
open scoped Classical

variable {X Z R : Type} [Fintype X] [DecidableEq X] [Fintype Z] [DecidableEq Z]
    [Fintype R] {o : X}

/-- A run with fixed coins and a fixed strategy on the other side. The
distinguished state o has no mark. All the actual addresses differ from o. -/
inductive Run (o : X) (Z : Type) : ℕ → (X → Z) → Prop where
  | stop (q : ℕ) (z : Z) : Run o Z q (fun _ => z)
  | ask {q : ℕ} {yes no : X → Z} (a : X) (real : a ≠ o)
      (hit : Run o Z q yes) (miss : Run o Z q no) :
      Run o Z (q+1) (fun x => if a = x then yes x else no x)

omit [Fintype X] [Fintype Z] [DecidableEq Z] in
theorem trace {q : ℕ} {v : X → Z} (run : Run o Z q v) :
    ∃ s : Finset X, s.card ≤ q ∧ o ∉ s ∧ ∀ x ∉ s, v x = v o := by
  induction run with
  | stop q z => exact ⟨∅,by simp⟩
  | @ask q yes no a ne _ _ _ ih =>
    obtain ⟨s,c,empty,fixed⟩ := ih
    refine ⟨insert a s,(card_insert_le ..).trans (by omega),?_,?_⟩
    · simp [ne.symm,empty]
    intro x hx
    have h : a ≠ x := by rintro rfl; simp at hx
    simp [h,ne,fixed x (fun e => hx (mem_insert_of_mem e))]

omit [Fintype X] [Fintype Z] [DecidableEq Z] in
private theorem check (s : Finset X) (off : o ∉ s) (a b : Z) :
    ∀ q, s.card ≤ q → Run o Z q (fun x => if x ∈ s then a else b) := by
  induction s using Finset.induction_on with
  | empty => intro q _; simp; exact Run.stop q b
  | @insert i s ni ih =>
    intro q small
    rw [card_insert_of_notMem ni] at small
    cases q with
    | zero => omega
    | succ q =>
      have ne : i ≠ o := by intro h; subst i; simp at off
      have sub : o ∉ s := fun e => off (mem_insert_of_mem e)
      have run := Run.ask i ne (Run.stop q a) (ih sub q (by omega))
      convert run using 1
      funext x
      by_cases e : i = x
      · subst x; simp
      · simp [e,Ne.symm e]

/-- If all hypothetical sheets are available, pick a rare sheet other than
the no-mark answer. Search its entire fiber, switching the answer on a hit. -/
theorem omitSheet (o : X) (f : X → Z) (room : 1 < Fintype.card Z) :
    ∃ (q : ℕ) (v : X → Z), q*(Fintype.card Z - 1) ≤ Fintype.card X - 1 ∧
      Run o Z q v ∧ ∀ x, v x ≠ f x := by
  let L := univ.erase (f o)
  let fiber (y : Z) := univ.filter fun x => f x = y
  have size : L.card = Fintype.card Z - 1 := by simp [L]
  obtain ⟨z,hz,best⟩ := L.exists_min_image (fun y => (fiber y).card)
    (card_pos.mp (by omega))
  have ne := (mem_erase.mp hz).1
  have off : o ∉ fiber z := fun e => ne (mem_filter.mp e).2.symm
  refine ⟨(fiber z).card,fun x => if x ∈ fiber z then f o else z,?_,
    check _ off _ _ _ le_rfl,?_⟩
  · have b := sum_le_sum best
    have sub : (univ.filter fun x => f x ∈ L) ⊆ univ.erase o := by
      intro x hx
      exact mem_erase.mpr ⟨fun e => ((mem_erase.mp (mem_filter.mp hx).2).1 (congrArg f e)),mem_univ _⟩
    simp only [sum_const,smul_eq_mul,size,fiber,sum_card_fiberwise_eq_card_filter] at b
    rw [mul_comm]
    exact b.trans ((card_le_card sub).trans (by simp))
  intro x
  by_cases e : f x = z
  · simp [fiber,e,ne.symm]
  · simp [fiber,e,Ne.symm e]


omit [Fintype X] [Fintype Z] [DecidableEq Z] in
/-- Couple every run with the same random tape in the no-mark world.
For each tape at most q marks can change the outcome. -/
theorem transfer {q : ℕ} (v : R → X → Z) (run : ∀ r, Run o Z q (v r)) (I : Finset X)
    (p : X → Z → Prop) [∀ x, DecidablePred (p x)] :
    (∑ r, (I.filter fun x => p x (v r o)).card) ≤
      (∑ x ∈ I, (univ.filter fun r => p x (v r x)).card) + Fintype.card R*q := by
  have point (r : R) : (I.filter fun x => p x (v r o)).card ≤
      (I.filter fun x => p x (v r x)).card + q := by
    obtain ⟨s,small,_,fixed⟩ := trace (run r)
    have sub : (I.filter fun x => p x (v r o)) ⊆ (I.filter fun x => p x (v r x)) ∪ s := by
      intro x hx
      by_cases h : x ∈ s
      · exact mem_union_right _ h
      exact mem_union_left _ (mem_filter.mpr ⟨(mem_filter.mp hx).1,by
        rw [fixed x h]
        exact (mem_filter.mp hx).2⟩)
    exact (card_le_card sub).trans ((card_union_le _ _).trans (by omega))
  have b := sum_le_sum (s:=univ) fun r _ => point r
  rw [sum_add_distrib,sum_const,card_univ,smul_eq_mul] at b
  refine b.trans_eq ?_
  congr 1
  have h := sum_comm (s:=univ) (t:=I) (f:=fun r x => if p x (v r x) then (1:ℕ) else 0)
  simpa only [sum_boole, Nat.cast_id] using h

/-- Completeness on the no-mark input versus soundness at every mark.
The prover strategy on the no-mark input can be reused on all of them. -/
theorem noProtocol [Nonempty R] {q : ℕ} (v : R → X → Bool) (run : ∀ r, Run o Bool q (v r))
    (yes : 2*Fintype.card R ≤ 3*(univ.filter fun r => v r o).card)
    (no : ∀ x, x ≠ o → 3*(univ.filter fun r => v r x).card ≤ Fintype.card R) :
    Fintype.card X - 1 ≤ 3*q := by
  let I := univ.erase o
  have b := transfer v run I (fun _ z => z = true)
  have first (r : R) : (I.filter fun _ => v r o = true).card =
      if v r o then I.card else 0 := by cases v r o <;> simp
  simp_rw [first] at b
  rw [← sum_filter,sum_const,smul_eq_mul] at b
  have small := sum_le_sum (s:=I) fun x hx => no x (mem_erase.mp hx).1
  rw [← mul_sum,sum_const,smul_eq_mul] at small
  have size : I.card = Fintype.card X - 1 := by simp [I]
  rw [← size]
  apply Nat.le_of_mul_le_mul_right _ (Fintype.card_pos (α:=R))
  linarith [Nat.mul_le_mul_right I.card yes]

/-- For equally large fibers, a relative saving of 1/c over a random
sheet requires at least the fiber size divided by c many equality probes. -/
theorem gap [Nonempty R] {q c B : ℕ} (f : X → Z)
    (fibers : ∀ z, (univ.filter fun x => f x = z).card = B)
    (pos : 0 < c) (v : R → X → Z) (run : ∀ r, Run o Z q (v r))
    (rare : ∀ x, c*Fintype.card Z*(univ.filter fun r => f x = v r x).card ≤
      (c-1)*Fintype.card R) :
    B ≤ c*q := by
  have b := transfer v run univ (fun x z => f x = z)
  simp_rw [fibers] at b
  rw [sum_const,card_univ,smul_eq_mul] at b
  have size : Fintype.card X = Fintype.card Z * B := by
    have h := (card_eq_sum_card_fiberwise (f:=f) (s:=univ) (t:=univ) fun _ _ => mem_univ _)
    simpa only [fibers,sum_const,smul_eq_mul,card_univ] using h
  have all := sum_le_sum (s:=univ) fun x _ => rare x
  rw [← mul_sum,sum_const,card_univ,smul_eq_mul,size] at all
  have z : 0 < Fintype.card Z := by
    have a := Fintype.card_pos_iff.mpr (show Nonempty X from ⟨o⟩)
    by_contra! zero
    rw [show Fintype.card Z = 0 by omega,zero_mul] at size
    omega
  apply Nat.le_of_mul_le_mul_left _ (Nat.mul_pos z (Fintype.card_pos (α:=R)))
  have ce : c = c-1+1 := by omega
  have next := Nat.mul_le_mul_left (c*Fintype.card Z) b
  nlinarith only [all,next,congrArg (fun u => u*Fintype.card Z*B*Fintype.card R) ce]

end Knowing.Marker
