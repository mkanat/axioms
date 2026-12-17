import Knowing.Tradeoff
import Mathlib.Algebra.BigOperators.Sym

/-! # The normalized mass of sorted degree profiles -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

variable {α : Type} [Fintype α] {n : ℕ} {w : α → ℝ}

/-- A profile with multiplicity r admits its full number of row
choices independently at each of its r occurrences. -/
def mass (w : α → ℝ) (s : Sym α n) : ℝ :=
  ((s : Multiset α).map w).prod

def once (w : α → ℝ) (s : Sym α n) : ℝ :=
  if (s : Multiset α).Nodup then mass w s else 0

def frequency (x : α) (s : Sym α n) : ℝ := (Multiset.count x (s : Multiset α) : ℝ)

def rows (α : Type) [Fintype α] (n : ℕ) : Finset (Sym α n) := univ.sym n

theorem all_mem (s : Sym α n) : s ∈ rows α n :=
  mem_sym_iff.mpr fun _ _ => mem_univ _

theorem total_frequency (s : Sym α n) :
    ∑ x, frequency x s = (n : ℝ) := by
  have eq := Finset.sum_count_of_mem_sym (show s ∈ univ.sym n from all_mem s)
  unfold frequency
  exact_mod_cast eq

omit [Fintype α] in
theorem mass_insert (x : α) (s : Sym α n) :
    mass w (Sym.cons x s) = w x * mass w s := by
  simp [mass,Sym.coe_cons]

omit [Fintype α] in
theorem frequency_insert (x : α) (s : Sym α n) :
    frequency x (Sym.cons x s) = frequency x s + 1 := by
  simp [frequency,Sym.coe_cons]

omit [Fintype α] in
theorem nonnegative (pos : ∀ x, 0 ≤ w x) (s : Sym α n) : 0 ≤ mass w s := by
  apply Multiset.prod_nonneg
  intro r hr
  obtain ⟨x,_,rfl⟩ := Multiset.mem_map.mp hr
  exact pos _

theorem sum_with (x : α) (F : Sym α (n+1) → ℝ) :
    ∑ s ∈ rows α (n+1), frequency x s * F s =
      ∑ a ∈ rows α n, (frequency x a+1) * F (Sym.cons x a) := by
  let I := (rows α n).image (Sym.cons x)
  have sub : I ⊆ rows α (n+1) := fun _ _ => all_mem _
  have remove : ∀ s ∈ rows α (n+1), s ∉ I → frequency x s * F s = 0 := by
    intro s _ h
    have no : x ∉ s := by
      intro hx
      obtain ⟨a,rfl⟩ := Sym.exists_cons_of_mem hx
      exact h (mem_image.mpr ⟨a,all_mem _,rfl⟩)
    have z : Multiset.count x (s : Multiset α) = 0 :=
      Multiset.count_eq_zero.mpr no
    simp [frequency,z]
  rw [← sum_subset sub remove]
  unfold I
  rw [sum_image]
  · simp only [frequency_insert]
  exact fun _ _ _ _ eq => (Sym.cons_inj_right _ _ _).mp eq

theorem by_row (F : ∀ {m}, Sym α m → ℝ) (n : ℕ) :
    ((n:ℝ)+1) * (∑ s ∈ rows α (n+1), F s) =
      ∑ a ∈ rows α n, ∑ x, (frequency x a+1) * F (Sym.cons x a) := by
  rw [mul_sum]
  calc
    _ = ∑ s ∈ rows α (n+1), ∑ x, frequency x s * F s := by
      apply sum_congr rfl
      intro s _
      rw [← sum_mul,total_frequency,Nat.cast_succ]
    _ = _ := by
      rw [sum_comm]
      simp_rw [sum_with (F:=F)]
      rw [sum_comm]

end Knowing.GraphCode
