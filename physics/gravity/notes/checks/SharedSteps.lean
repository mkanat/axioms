import Mathlib.Order.Setoid.Partition
import Mathlib.Data.Fintype.Quotient
import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-! Inertia by counting. Entries stand for proposed steps in a drawing.
Only the final positions are occupied at the next reading. -/
set_option autoImplicit false
noncomputable section
namespace Transfers
open Finset
open scoped Classical

variable {I V : Type*} [NormedAddCommGroup V]

/-- A replacement preserving the step of one pair's Collection. -/
def shift (v : I → V) (i j : I) (d : V) (k : I) : V :=
  v k + (if i = k then d else 0) - (if j = k then d else 0)

inductive Chain : (I → V) → (I → V) → Prop where
  | start (u) : Chain u u
  | more {u v} (earlier : Chain u v) {i j : I} (diff : i ≠ j) (d : V) :
      Chain u (shift v i j d)

variable [Fintype I] {u v : I → V}

theorem total (h : Chain u v) : ∑ i, u i = ∑ i, v i := by
  induction h with
  | start => rfl
  | more h diff d ih =>
    simp only [shift, sum_sub_distrib, sum_add_distrib, sum_ite_eq, mem_univ, ite_true,
      add_sub_cancel_right, ih]

omit [Fintype I] in
/-- Match the target one entry at a time, carrying all differences at p. -/
lemma match_except (u v : I → V) (p : I) (s : Finset I) (out : p ∉ s) :
    ∃ w, Chain u w ∧ ∀ i ∈ s, w i = v i := by
  induction s using Finset.induction_on with
  | empty => exact ⟨u, .start u, by simp⟩
  | @insert i s hi ih =>
    rw [mem_insert, not_or] at out
    obtain ⟨w, h, hw⟩ := ih out.2
    refine ⟨_, .more h (Ne.symm out.1) (v i - w i), ?_⟩
    intro k hk
    rcases mem_insert.mp hk with rfl|hk
    · simp [shift, out.1]
    · have ik : i ≠ k := fun eq => hi (eq ▸ hk)
      have pk : p ≠ k := fun eq => out.2 (eq ▸ hk)
      simp [shift, ik, pk, hw _ hk]

/-- A finite chain exists exactly when the totals agree. This is an
algebraic statement about the proposals, with no assertion that all
transfers occur in a given physical system. -/
theorem chain_iff [Nonempty I] : Chain u v ↔ ∑ i, u i = ∑ i, v i := by
  refine ⟨total, fun h => ?_⟩
  obtain ⟨p⟩ := ‹Nonempty I›
  obtain ⟨w, hw, e⟩ := match_except u v p (univ.erase p) (by simp)
  have eq : ∑ i, w i = ∑ i, v i := (total hw).symm.trans h
  have same : w = v := by
    funext i
    by_cases ip : i = p
    · subst i
      rw [← add_sum_erase _ w (mem_univ p), ← add_sum_erase _ v (mem_univ p),
        sum_congr rfl e] at eq
      exact add_right_cancel eq
    exact e _ (mem_erase.mpr ⟨ip, mem_univ _⟩)
  exact same ▸ hw

section
variable [NormedSpace ℝ V]

def meanStep (s : Finset I) (u : I → V) := (s.card:ℝ)⁻¹ • ∑ i ∈ s, u i

theorem common_iff [Nonempty I] (u : I → V) (d : V) :
    Chain u (fun _ => d) ↔ meanStep univ u = d := by
  have nz : ((univ : Finset I).card:ℝ) ≠ 0 := by
    exact_mod_cast ne_of_gt (card_pos.mpr (univ_nonempty : (univ : Finset I).Nonempty))
  rw [chain_iff, sum_const, ← Nat.cast_smul_eq_nsmul ℝ, meanStep,
    inv_smul_eq_iff₀ nz]

/-- No linearity, symmetry or continuity of the readout is assumed. -/
theorem unique_reading [Nonempty I] (read : (I → V) → V)
    (follows : ∀ d, read (fun _ => d) = d)
    (internal : ∀ w i j, i ≠ j → ∀ d, read (shift w i j d) = read w) (u : I → V) :
    read u = meanStep univ u := by
  have keep {a b : I → V} (h : Chain a b) : read a = read b := by
    induction h with
    | start => rfl
    | more h diff d ih => rw [internal _ _ _ diff, ih]
  exact (keep ((common_iff u _).mpr rfl)).trans (follows _)

end

/-- Recoil of two groups whose members have individually taken a common
change of step. This needs no choice of how to locate a group's center. -/
theorem recoil (s : Finset I) (balanced : Chain u v) {a b : V}
    (left : ∀ i ∈ s, v i - u i = a) (right : ∀ i ∈ sᶜ, v i - u i = b) :
    s.card • a = - (sᶜ.card • b) := by
  have zero : ∑ i, (v i - u i) = 0 := by
    rw [sum_sub_distrib, total balanced, sub_self]
  rw [← sum_add_sum_compl s, sum_congr rfl left, sum_congr rfl right,
    sum_const, sum_const] at zero
  exact eq_neg_of_add_eq_zero_left zero

end Transfers

/-! A proposed Rule for coincident destinations. A Setoid is a partition
of the labels. Each round takes the least partition containing all old
groups and all the new coincidences. -/
namespace SharedSteps
open Finset Transfers
open scoped Classical

variable {I V : Type*} [Fintype I] [NormedAddCommGroup V] [NormedSpace ℝ V]

def members (r : Setoid I) (q : Quotient r) : Finset I :=
  univ.filter fun i => Quotient.mk r i = q

lemma inhabited (r : Setoid I) (q : Quotient r) : (members r q).Nonempty := by
  obtain ⟨i, rfl⟩ := Quotient.mk_surjective q
  exact ⟨i, by simp [members]⟩

/-- Every average uses the original proposals of all members. -/
def step (u : I → V) (r : Setoid I) (i : I) : V :=
  meanStep (members r (Quotient.mk r i)) u

def land (x u : I → V) (r : Setoid I) (i : I) := x i + step u r i

abbrev merge (x u : I → V) (r : Setoid I) := r ⊔ Setoid.ker (land x u r)

/-- N-1 rounds suffice, with no effect from extra rounds after settlement. -/
abbrev settled (x u : I → V) := (merge x u)^[Fintype.card I - 1] ⊥

lemma original (u : I → V) : step u ⊥ = u := by
  funext i
  have singleton : members ⊥ (Quotient.mk ⊥ i) = {i} := by
    ext j
    simp [members, Quotient.eq]
  simp [step, singleton, meanStep]

theorem group_total (u : I → V) (r : Setoid I) (q : Quotient r) :
    ∑ i ∈ members r q, step u r i = ∑ i ∈ members r q, u i := by
  have eq (i : I) (hi : i ∈ members r q) :
      step u r i = meanStep (members r q) u := by
    rw [step, (mem_filter.mp hi).2]
  have nz : ((members r q).card : ℝ) ≠ 0 := by
    exact_mod_cast ne_of_gt (card_pos.mpr (inhabited r q))
  rw [sum_congr rfl eq, sum_const, ← Nat.cast_smul_eq_nsmul ℝ,
    meanStep, smul_smul, mul_inv_cancel₀ nz, one_smul]

theorem total (u : I → V) (r : Setoid I) : ∑ i, step u r i = ∑ i, u i := by
  rw [← sum_fiberwise univ (Quotient.mk r) (step u r), ← sum_fiberwise univ (Quotient.mk r) u]
  exact sum_congr rfl (fun q _ => group_total u r q)

theorem same_motion [Nonempty I] (u : I → V) (r : Setoid I) : Chain u (step u r) :=
  chain_iff.mpr (total u r).symm

lemma frozen {x : I → V} (hx : Function.Injective x) (u : I → V) (r : Setoid I) :
    merge x u r = r ↔ Function.Injective (land x u r) := by
  rw [merge, sup_eq_left, Setoid.le_def]
  constructor
  · intro h i j e
    have eq : Quotient.mk r i = Quotient.mk r j := Quotient.sound (h e)
    apply hx
    unfold land step at e
    rw [eq] at e
    exact add_right_cancel e
  · intro h i j e
    have ij := h e
    rw [ij]

lemma smaller (x u : I → V) (r : Setoid I) (diff : merge x u r ≠ r) :
    Fintype.card (Quotient (merge x u r)) < Fintype.card (Quotient r) := by
  let s := merge x u r
  have le : r ≤ s := le_sup_left
  let f : Quotient r → Quotient s :=
    Quotient.lift (Quotient.mk s) (fun _ _ e => Quotient.sound (Setoid.le_def.mp le e))
  apply Fintype.card_lt_of_surjective_not_injective f
  · intro p
    obtain ⟨i, rfl⟩ := Quotient.mk_surjective p
    exact ⟨Quotient.mk r i, rfl⟩
  · intro inj
    apply diff
    refine le_antisymm ?_ le
    rw [Setoid.le_def]
    intro i j e
    exact Quotient.exact (inj (a₁ := Quotient.mk r i) (a₂ := Quotient.mk r j)
      (Quotient.sound (s := s) e))

theorem resolves {x : I → V} (hx : Function.Injective x) (u : I → V) :
    Function.Injective (land x u (settled x u)) := by
  cases isEmpty_or_nonempty I with
  | inl empty => exact fun i => isEmptyElim i
  | inr pop =>
    obtain ⟨a⟩ := pop
    have finish (k : ℕ) (r : Setoid I) (bound : Fintype.card (Quotient r) ≤ k+1) :
        Function.Injective (land x u ((merge x u)^[k] r)) := by
      induction k generalizing r with
      | zero =>
        apply (frozen hx u r).mp
        by_contra h
        have drop := smaller x u r h
        have pos : 0 < Fintype.card (Quotient (merge x u r)) :=
          Fintype.card_pos_iff.mpr ⟨Quotient.mk _ a⟩
        omega
      | succ k ih =>
        rw [Function.iterate_succ_apply]
        by_cases e : merge x u r = r
        · rw [e, Function.iterate_fixed e]
          exact (frozen hx u r).mp e
        · exact ih _ (by have := smaller x u r e; omega)
    exact finish _ ⊥ (by have := Fintype.card_quotient_le (⊥ : Setoid I); omega)

theorem no_conflict {x : I → V} (hx : Function.Injective x) (u : I → V)
    (free : Function.Injective (fun i => x i + u i)) :
    step u (settled x u) = u := by
  have h : merge x u ⊥ = ⊥ := by
    rw [frozen hx]
    unfold land
    rw [original]
    exact free
  rw [settled, Function.iterate_fixed h, original]

/-- If all proposals meet at one point, the first round joins everyone. -/
lemma together {x u : I → V} (many : 2 ≤ Fintype.card I)
    (meet : Function.IsConst (fun i => x i + u i)) :
    settled x u = ⊤ := by
  have first : merge x u ⊥ = ⊤ := by
    rw [merge, bot_sup_eq, Setoid.ker_eq_top_iff]
    unfold land
    rw [original]
    exact meet
  have stable : merge x u ⊤ = ⊤ := top_sup_eq _
  rw [settled, show Fintype.card I - 1 = Fintype.card I - 2 + 1 by omega,
    Function.iterate_succ_apply, first, Function.iterate_fixed stable]

theorem still {x u : I → V} (many : 2 ≤ Fintype.card I)
    (meet : Function.IsConst (fun i => x i + u i)) (rest : ∑ i, u i = 0) :
    step u (settled x u) = 0 := by
  rw [together many meet]
  funext i
  have all : members (⊤ : Setoid I) (Quotient.mk _ i) = univ := by
    ext j
    simp [members, Quotient.eq]
  rw [step, all, meanStep, rest, smul_zero, Pi.zero_apply]

end SharedSteps

namespace Transfers
open Finset
open scoped RealInnerProductSpace

/-- What sharing removes, expressed entirely in squared lengths. -/
theorem loss {I V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (s : Finset I) (u : I → V) (d : V) (same : ∑ i ∈ s, u i = (s.card : ℝ) • d) :
    ∑ i ∈ s, ‖u i‖^2 - (s.card : ℝ) * ‖d‖^2 = ∑ i ∈ s, ‖u i - d‖^2 := by
  simp only [norm_sub_sq_real, sum_add_distrib, sum_sub_distrib, ← mul_sum,
    ← sum_inner, same, real_inner_smul_left, real_inner_self_eq_norm_sq,
    sum_const, nsmul_eq_mul]
  ring

end Transfers
