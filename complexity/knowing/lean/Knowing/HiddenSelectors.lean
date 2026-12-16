import Knowing.QueryBands

/-!
# An oracle with hidden selectors defeats all the given predictors

Iterate the inverse probability parameter at the shorter lengths. The
least of the resulting thresholds controls the cost of a complete run.
-/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

def cutoff (g : ℕ → ℕ) (n : ℕ) : ℕ → ℕ
  | 0 => n/4
  | i+1 => g (cutoff g n i)/4

variable {g : ℕ → ℕ} {n M i h : ℕ}

theorem descend (slow : ∀ x, g x ≤ x) (n : ℕ) :
    Antitone (cutoff g n) := by
  apply antitone_nat_of_succ_le
  intro j
  rw [cutoff]
  have := slow (cutoff g n j)
  omega

theorem fits (slow : ∀ x, g x ≤ x) (room : M ≤ 2^(2*cutoff g n h)) (lo : i < h) :
    M*2^(2*cutoff g n (i+1)) ≤ 2^cutoff g n i := by
  have le := descend slow n (show i+1 ≤ h from lo)
  have small := slow (cutoff g n i)
  refine (Nat.mul_le_mul_right _ room).trans ?_
  rw [← pow_add]
  apply Nat.pow_le_pow_right (by decide)
  rw [cutoff] at le ⊢
  omega

variable {A I X J : Type} [Fintype A] [Fintype I] [Fintype J]
  {S : I → Type} [∀ i, Fintype (S i)] {T : Table (A → Bool) I X S}
  {p ε : ℝ} {q : ℕ}

theorem variable_count {f : World (A → Bool) S → A → Bool}
    (run : Charged T p f) (a : 0 ≤ ε) (b : ε ≤ 1) :
    ((Bad ε f).card:ℝ) ≤ Fintype.card (World (A → Bool) S) *
      exp (p-ε^2*Fintype.card A/2) := by
  have bound := run.total (near ε) (by positivity) (near_size a b)
  have same : Fintype.card (World (A → Bool) S) =
      Fintype.card (A → Bool) * Fintype.card (∀ i, S i) := Fintype.card_prod _ _
  refine bound.trans ?_
  rw [same,Nat.cast_mul,exp_sub,exp_neg,div_eq_mul_inv]
  exact le_of_eq (by ring)

/-- The assumption on each question reflects its address. Old or public
questions are free. A new question either probes a large entry or expands
to a computation on shorter addresses. -/
structure Survey (T : Table (A → Bool) I X S) (g : ℕ → ℕ) (n M h : ℕ) where
  can : ℕ → (World (A → Bool) S → Bool) → Prop
  base : ∀ f, can 0 f → Direct T n f
  step : ∀ i < h, ∀ f, can (i+1) f → can i f ∨
    Direct T (g (cutoff g n i)) f ∨ Reads (can i) (M*2^cutoff g n i) f

omit [Fintype A] [Fintype I] in
theorem Direct.weaken {a b : ℕ} {f : World (A → Bool) S → Bool}
    (d : Direct T b f) (le : a ≤ b) : Direct T a f := by
  rcases d with const|⟨i,x,size,eq⟩
  · exact Or.inl const
  exact Or.inr ⟨i,x,(Nat.pow_le_pow_right (by decide) le).trans size,eq⟩

def Survey.bands (U : Survey T g n M h) (slow : ∀ x, g x ≤ x)
    (room : M ≤ 2^(2*cutoff g n h)) : Bands T (cutoff g n) M h where
  can := U.can
  base f a := (U.base f a).weaken (by rw [cutoff]; omega)
  fits _ le := fits slow room le
  down _ _ := descend slow n (Nat.le_succ _)
  step i le f a := by
    rcases U.step i le f a with old|live|read
    · exact Or.inl old
    · exact Or.inr (Or.inl (live.weaken (by rw [cutoff]; omega)))
    exact Or.inr (Or.inr read)

theorem Survey.escape [∀ i, Nonempty (S i)] (U : Survey T g n M h) (slow : ∀ x, g x ≤ x)
    (room : M ≤ 2^(2*cutoff g n h)) (plans : J → World (A → Bool) S → A → Bool)
    (run : ∀ j, Reads (U.can h) q (plans j)) (a : 0 ≤ ε) (b : ε ≤ 1)
    (few : (Fintype.card J:ℝ) * exp (q*unitCost (2*cutoff g n h)-ε^2*Fintype.card A/2) < 1) :
    ∃ w, ∀ j, ((univ.filter fun i => plans j w i = w.1 i).card:ℝ) <
      (1/2+ε) * Fintype.card A := by
  have one (j) := variable_count ((U.bands slow room).run (q:=q) (v:=plans j) (run j)) a b
  by_contra! no
  have covers : (univ : Finset (World (A → Bool) S)) ⊆ univ.biUnion (fun j => Bad ε (plans j)) := by
    intro w _
    obtain ⟨j,good⟩ := no w
    exact mem_biUnion.mpr ⟨j,mem_univ _,(mem_successes ..).mpr ⟨mem_univ _,(near_iff ..).mpr good⟩⟩
  have r := (Nat.cast_le.mpr (card_le_card covers)).trans
    (combine _ _ (fun j _ => one j))
  rw [card_univ,card_univ,mul_left_comm] at r
  have t := mul_lt_mul_of_pos_left few
    (by exact_mod_cast Fintype.card_pos : (0:ℝ) < Fintype.card (World (A → Bool) S))
  rw [mul_one] at t
  exact (not_lt_of_ge r) t

end Knowing.Layers
