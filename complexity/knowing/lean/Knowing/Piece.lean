import Knowing.SignRow
import Mathlib.Data.Fintype.Perm
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! # At most one independent switch per two rows in a convex sign system -/

noncomputable section
namespace Knowing.Signs
open Finset

variable {V : Type} [DecidableEq V]

def Two (S : Finset (Equiv.Perm V)) :=
  ∀ i, ∀ σ ∈ S, ∀ τ ∈ S, ∀ π ∈ S, σ i ≠ τ i → π i = σ i ∨ π i = τ i

def InverseTwo (S : Finset (Equiv.Perm V)) :=
  ∀ i, ∀ σ ∈ S, ∀ τ ∈ S, ∀ π ∈ S, σ.symm i ≠ τ.symm i →
    π.symm i = σ.symm i ∨ π.symm i = τ.symm i

theorem limited (S : Finset (Equiv.Perm V)) (r : Two S) (c : InverseTwo S)
    (A : Finset V) (fixed : ∀ σ ∈ S, ∀ τ ∈ S, ∀ i ∉ A, σ i = τ i) :
    S.card ≤ 2^(A.card/2) := by
  induction A using Finset.strongInductionOn generalizing S with
  | _ A ih =>
    by_cases few : S.card ≤ 1
    · exact le_trans few (Nat.one_le_pow _ _ (by decide))
    obtain ⟨σ,hσ,τ,hτ,ne⟩ := one_lt_card.mp (not_le.mp few)
    obtain ⟨i,hi⟩ := not_forall.mp (mt Equiv.ext ne)
    let j := τ.symm (σ i)
    have he : τ j = σ i := τ.apply_symm_apply _
    have diff : i ≠ j := fun eq => hi (he.symm.trans (congrArg τ eq.symm))
    have hj : σ j ≠ τ j := by rw [he]; exact σ.injective.ne diff.symm
    have ia : i ∈ A := by by_contra no; exact hi (fixed _ hσ _ hτ _ no)
    have ja : j ∈ A := by by_contra no; exact hj (fixed _ hσ _ hτ _ no)
    let B := (A.erase i).erase j
    have jb : j ∈ A.erase i := mem_erase.mpr ⟨diff.symm,ja⟩
    have bsize : B.card + 2 = A.card := by
      have e := card_erase_add_one ia
      have f := card_erase_add_one jb
      unfold B
      omega
    have sub : B ⊂ A := ⟨(erase_subset _ _).trans (erase_subset _ _),
      fun h => by have := card_le_card h; omega⟩
    have pair (π) (hπ : π ∈ S) : (π i = σ i ∧ π j = σ j) ∨
        (π i = τ i ∧ π j = τ j) := by
      rcases r i σ hσ τ hτ π hπ hi with eq | eq
      · refine .inl ⟨eq,(r j σ hσ τ hτ π hπ hj).resolve_right ?_⟩
        exact fun bad => diff (π.injective (eq.trans (he.symm.trans bad.symm)))
      refine .inr ⟨eq, ?_⟩
      have opt := c (σ i) σ hσ τ hτ π hπ (by simpa using diff)
      rw [Equiv.symm_apply_apply] at opt
      rcases opt with x|x
      · exact False.elim (hi ((π.symm_apply_eq.mp x).trans eq))
      exact (π.symm_apply_eq.mp x).symm.trans he.symm
    have bound (D : Finset (Equiv.Perm V)) (d : D ⊆ S)
        (same : ∀ π ∈ D, ∀ ρ ∈ D, π i = ρ i ∧ π j = ρ j) :
        D.card ≤ 2^(B.card/2) := by
      apply ih B sub D
      · exact fun x _ h₁ _ h₂ _ h₃ => r x _ (d h₁) _ (d h₂) _ (d h₃)
      · exact fun x _ h₁ _ h₂ _ h₃ => c x _ (d h₁) _ (d h₂) _ (d h₃)
      intro π hπ ρ hρ k hk
      by_cases ki : k = i
      · exact ki ▸ (same π hπ ρ hρ).1
      by_cases kj : k = j
      · exact kj ▸ (same π hπ ρ hρ).2
      exact fixed _ (d hπ) _ (d hρ) k (fun hh => hk (by simp [B,ki,kj,hh]))
    let P := fun π : Equiv.Perm V => π i = σ i
    have left : (S.filter P).card ≤ 2^(B.card/2) := by
      apply bound _ (filter_subset ..)
      intro π hπ ρ hρ
      obtain ⟨h₁,h₂⟩ := mem_filter.mp hπ
      obtain ⟨h₃,h₄⟩ := mem_filter.mp hρ
      unfold P at h₂ h₄
      have p := pair π h₁
      have q := pair ρ h₃
      grind
    have right : (S.filter (fun π => ¬P π)).card ≤ 2^(B.card/2) := by
      apply bound _ (filter_subset ..)
      intro π hπ ρ hρ
      obtain ⟨h₁,h₂⟩ := mem_filter.mp hπ
      obtain ⟨h₃,h₄⟩ := mem_filter.mp hρ
      unfold P at h₂ h₄
      have p := pair π h₁
      have q := pair ρ h₃
      grind
    rw [show A.card/2 = B.card/2 + 1 by omega, pow_succ, mul_two,
      ← card_filter_add_card_filter_not P]
    exact Nat.add_le_add left right

/-- A convex sign representation after taking positive rescalings.
The row and column predicates allow partial pins. -/
structure Piece (V : Type) where
  row : V → Set (V → ℝ)
  col : V → Set (V → ℝ)
  rows : ∀ i, Mix (row i) ∧ Safe (row i)
  cols : ∀ j, Mix (col j) ∧ Safe (col j)

def realizes (C : Piece V) (σ : Equiv.Perm V) :=
  (∀ i, ∃ x ∈ C.row i, Picks x (σ i)) ∧ (∀ j, ∃ x ∈ C.col j, Picks x (σ.symm j))

variable [Fintype V]

theorem capacity (C : Piece V) (S : Finset (Equiv.Perm V))
    (h : ∀ σ ∈ S, realizes C σ) : S.card ≤ 2^(Fintype.card V/2) := by
  rw [← card_univ]
  apply limited S _ _ univ (by simp)
  · intro i σ hσ τ hτ π hπ
    obtain ⟨x,hx,px⟩ := (h σ hσ).1 i
    obtain ⟨y,hy,py⟩ := (h τ hτ).1 i
    obtain ⟨z,hz,pz⟩ := (h π hπ).1 i
    exact no_third (C.rows i).1 (C.rows i).2 hx hy hz px py pz
  · intro i σ hσ τ hτ π hπ
    obtain ⟨x,hx,px⟩ := (h σ hσ).2 i
    obtain ⟨y,hy,py⟩ := (h τ hτ).2 i
    obtain ⟨z,hz,pz⟩ := (h π hπ).2 i
    exact no_third (C.cols i).1 (C.cols i).2 hx hy hz px py pz

open scoped Classical in
theorem cover {I : Type} [Fintype I] (C : I → Piece V)
    (h : ∀ σ, ∃ i, realizes (C i) σ) :
    Nat.factorial (Fintype.card V) ≤ Fintype.card I * 2^(Fintype.card V/2) := by
  let D := fun i => univ.filter (realizes (C i))
  have sub : (univ : Finset (Equiv.Perm V)) ⊆ univ.biUnion D := by
    intro σ _
    obtain ⟨i,hi⟩ := h σ
    exact mem_biUnion.mpr ⟨i,mem_univ _,mem_filter.mpr ⟨mem_univ _,hi⟩⟩
  have total := (card_le_card sub).trans card_biUnion_le
  rw [card_univ,Fintype.card_perm] at total
  refine total.trans ?_
  have bound : ∀ i ∈ (univ : Finset I), (D i).card ≤ 2^(Fintype.card V/2) :=
    fun i _ => capacity (C i) _ (fun _ hi => (mem_filter.mp hi).2)
  simpa using sum_le_sum bound

end Knowing.Signs
