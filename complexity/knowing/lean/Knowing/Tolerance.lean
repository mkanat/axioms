import Knowing.MatchBook
import Mathlib.Combinatorics.Hall.Finite
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith

/-!
# The threshold for testing a missing edge

Use strict inequalities and homogeneous linear equations only. A row or
column has total mass s. Requiring the mass on each missing edge to be
less than s / ⌊(n+1)²/4⌋ suffices to force a perfect matching.
-/

noncomputable section
namespace Knowing.Mass
open Finset Matching
open scoped Classical

variable {V : Type} [Fintype V] [DecidableEq V]

def threshold (n : ℕ) := (n+1)^2 / 4

theorem area (r c n : ℕ) (h : r + c = n + 1) : r*c ≤ threshold n := by
  rw [threshold, Nat.le_div_iff_mul_le (by decide : 0 < 4), ← h]
  nlinarith [sq_nonneg ((r:ℤ)-c)]

theorem threshold_pos {n : ℕ} (hn : 0 < n) : 0 < threshold n := by
  have h := area 1 n n (by omega)
  omega

structure Balanced (x : V → V → ℝ) (s : ℝ) : Prop where
  scale : 0 < s
  pos : ∀ i j, 0 < x i j
  row : ∀ i, ∑ j, x i j = s
  col : ∀ j, ∑ i, x i j = s

def Feasible (g : Graph V) (D : ℝ) :=
  ∃ x s, Balanced x s ∧ ∀ i j, ¬g i j → D * x i j < s

/-- A deficient set contains a rectangle of nonedges of dimensions r+c=n+1. -/
theorem rectangle {g : Graph V} (h : ¬perfect g) :
    ∃ A B : Finset V, A.card + B.card = Fintype.card V + 1 ∧
      ∀ i ∈ A, ∀ j ∈ B, ¬g i j := by
  let N := fun i => univ.filter (g i)
  have no : ¬∀ U : Finset V, U.card ≤ (U.biUnion N).card := by
    intro hall
    obtain ⟨f,inj,ok⟩ := (all_card_le_biUnion_card_iff_existsInjective' N).mp hall
    exact h ⟨Equiv.ofBijective f ⟨inj,Finite.surjective_of_injective inj⟩,
      fun i => (mem_filter.mp (ok i)).2⟩
  obtain ⟨U,hu⟩ := not_forall.mp no
  obtain ⟨A,sub,e⟩ := exists_subset_card_eq (Nat.succ_le_of_lt (not_le.mp hu))
  refine ⟨A,(U.biUnion N)ᶜ,?_,?_⟩
  · have := card_add_card_compl (U.biUnion N)
    omega
  intro i hi j hj hit
  exact (mem_compl.mp hj) (mem_biUnion.mpr ⟨i,sub hi, mem_filter.mpr ⟨mem_univ _,hit⟩⟩)

theorem rectangle_mass {x : V → V → ℝ} {s : ℝ} (m : Balanced x s)
    {A B : Finset V} (h : A.card + B.card = Fintype.card V + 1) :
    s ≤ ∑ i ∈ A, ∑ j ∈ B, x i j := by
  have h₁ : ∑ i ∈ A, ∑ j ∈ Bᶜ, x i j ≤ (Bᶜ.card:ℝ) * s := by
    rw [sum_comm, ← nsmul_eq_mul, ← sum_const]
    exact sum_le_sum (fun j _ => by
      rw [← m.col j]
      exact sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun i _ _ => (m.pos i j).le))
  have h₂ : (∑ i ∈ A, ∑ j ∈ B, x i j) + (∑ i ∈ A, ∑ j ∈ Bᶜ, x i j) =
      (A.card:ℝ) * s := by
    rw [← sum_add_distrib]
    simp [sum_add_sum_compl, m.row]
  have he : (A.card:ℝ) = Bᶜ.card + (1:ℝ) := by
    have := card_add_card_compl B
    exact_mod_cast (show A.card = Bᶜ.card + 1 by omega)
  rw [he] at h₂
  linarith

theorem necessary {g : Graph V} {D : ℝ} (d : (threshold (Fintype.card V):ℝ) ≤ D)
    (h : Feasible g D) : perfect g := by
  by_contra no
  obtain ⟨A,B,sz,bad⟩ := rectangle no
  obtain ⟨x,s,m,small⟩ := h
  have na : A.Nonempty := card_pos.mp (by have := card_le_univ B; omega)
  have nb : B.Nonempty := card_pos.mp (by have := card_le_univ A; omega)
  have he : (A.card:ℝ) * B.card ≤ D := le_trans (by exact_mod_cast area _ _ _ sz) d
  apply not_lt_of_ge (mul_le_mul_of_nonneg_right he m.scale.le)
  calc
    D*s ≤ D*(∑ i ∈ A, ∑ j ∈ B, x i j) :=
      mul_le_mul_of_nonneg_left (rectangle_mass m sz) (le_trans (Nat.cast_nonneg _) d)
    _ = ∑ i ∈ A, ∑ j ∈ B, D*x i j := by simp only [mul_sum]
    _ < ∑ _i ∈ A, ∑ _j ∈ B, s := sum_lt_sum_of_nonempty na fun i hi =>
      sum_lt_sum_of_nonempty nb fun j hj => small i j (bad i hi j hj)
    _ = _ := by simp [mul_assoc]


theorem sufficient {g : Graph V} (h : perfect g) (D : ℝ) (hd : 0 ≤ D) :
    Feasible g D := by
  obtain ⟨σ,hσ⟩ := h
  let x := fun i j => ((if σ i = j then D + 1 else 0) + 1 : ℝ)
  refine ⟨x,D+1+Fintype.card V,⟨by positivity,?_,?_,?_⟩,?_⟩
  · intro i j
    unfold x
    split <;> positivity
  · intro i
    simp [x,sum_add_distrib]
  · intro j
    simp [x,sum_add_distrib,← Equiv.eq_symm_apply]
  intro i j miss
  have ne : σ i ≠ j := by rintro rfl; exact miss (hσ i)
  simp [x,ne]
  linarith [Nat.cast_nonneg (α:=ℝ) (Fintype.card V)]

theorem exact_test (g : Graph V) :
    perfect g ↔ Feasible g (threshold (Fintype.card V)) :=
  ⟨fun h => sufficient h _ (Nat.cast_nonneg _), necessary le_rfl⟩

theorem all_pins {k n : ℕ} (hk : 0 < k) (w : Labels k n) (ρ : Pins n) :
    possible (book w) ρ (some false) ↔ Feasible (visible w ρ) (threshold k) := by
  rw [Matching.all_pins hk, exact_test, Fintype.card_fin]

end Knowing.Mass
