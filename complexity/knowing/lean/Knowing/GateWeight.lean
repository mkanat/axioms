import Knowing.SparseMessage
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp

/-! # Covering changed gates by their input wires -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

variable {n s L : ℕ} {p : Word → ℝ} {M : Bits n → Word → Bool} {v : Board n}

def wt (p : Word → ℝ) (U : Finset Word) := ∑ a ∈ U, p a

theorem wt_mono (pos : ∀ a, 0 ≤ p a) {S T : Finset Word} (sub : S ⊆ T) :
    wt p S ≤ wt p T :=
  sum_le_sum_of_subset_of_nonneg sub fun a _ _ => pos a

theorem wt_union (pos : ∀ a, 0 ≤ p a) (S T : Finset Word) :
    wt p (S ∪ T) ≤ wt p S + wt p T :=
  (le_add_of_nonneg_right (sum_nonneg (s:=S ∩ T) (f:=p) fun a _ => pos a)).trans_eq
    sum_union_inter

theorem wt_cover (pos : ∀ a, 0 ≤ p a) (v : Board n) (S : Bits n) :
    wt p (S.biUnion v) ≤ ∑ i ∈ S, wt p (v i) := by
  induction S using Finset.induction_on with
  | empty => simp [wt]
  | @insert i S h ih =>
    rw [biUnion_insert,sum_insert h]
    exact (wt_union pos _ _).trans (add_le_add le_rfl ih)

/-- A changed middle gate must have an input incident with the union of the messages.
We only use this consequence of the usual local dependence rule. -/
def Supported (v : Board n) (M : Bits n → Word → Bool) : Prop :=
  ∀ S T a, M S a ≠ M T a → a ∈ (S ∪ T).biUnion v

def changed (v : Board n) (M : Bits n → Word → Bool) (S T : Bits n) :=
  (sites v).filter fun a => M S a ≠ M T a

def Distant (v : Board n) (M : Bits n → Word → Bool) (p : Word → ℝ) : Prop :=
  Supported v M ∧ (∀ a, 0 ≤ p a) ∧
    ∀ S T, S ≠ T → 1/4 ≤ wt p (changed v M S T)

/-- Two equal-weight messages agreeing on C can use at most the mass of E plus
the uncovered wires of at most twice as many inputs as the message weight. -/
theorem too_close (far : Distant v M p) (R : Bits n) (C E U : Finset Word)
    (hl : 0 < L) (hs : 0 < s) (small : s ≤ 2^L)
    (many : 2^(6*L) ≤ R.card) (few : C.card ≤ 3*(s*L))
    (cover : ∀ i ∈ R, v i ∩ U ⊆ C ∪ E)
    (light : wt p E ≤ 1/8)
    (tail : ∀ i ∈ R, (s:ℝ) * wt p (v i \ U) ≤ 1/32) : False := by
  obtain ⟨S,T,hS,hT,ls,lt,ne,e⟩ := collision M R C hl hs small many few
  obtain ⟨locality,pos,dist⟩ := far
  let f := fun i => v i \ U
  have sub : S ∪ T ⊆ R := union_subset hS hT
  have inc : changed v M S T ⊆ E ∪ (S ∪ T).biUnion f := by
    intro a ha
    have dif := (mem_filter.mp ha).2
    obtain ⟨i,hi,m⟩ := mem_biUnion.mp (locality S T a dif)
    by_cases yes : a ∈ U
    · exact mem_union.mpr (.inl ((mem_union.mp (cover i (sub hi) (mem_inter.mpr ⟨m,yes⟩))).resolve_left
        fun hc => dif (e a hc)))
    exact mem_union.mpr (.inr (mem_biUnion.mpr ⟨i,hi,mem_sdiff.mpr ⟨m,yes⟩⟩))
  have h : (s:ℝ) * (∑ i ∈ S ∪ T, wt p (f i)) ≤ (s:ℝ) * (1/16) := by
    rw [mul_sum]
    refine (sum_le_sum (fun i hi => tail i (sub hi))).trans ?_
    have count : ((S ∪ T).card:ℝ) ≤ s + (s:ℝ) := by
      exact_mod_cast (card_union_le S T).trans (by omega : S.card+T.card ≤ s+s)
    rw [sum_const,nsmul_eq_mul]
    linarith
  have bound := le_of_mul_le_mul_left h (Nat.cast_pos.mpr hs)
  have hi := (dist S T ne).trans ((wt_mono pos inc).trans ((wt_union pos _ _).trans
    (add_le_add light ((wt_cover pos f _).trans bound))))
  norm_num at hi

end Knowing.Encoder
