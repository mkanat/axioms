import Knowing.LightTests

/-! # How many different subsets a question can select -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I : Type} [Fintype I] {M : I → Finset A} {k a b : ℕ}

def support (M : I → Finset A) (u : A) := univ.filter fun i => u ∈ M i
def tests (M : I → Finset A) := insert ∅ ((univ.biUnion M).image (support M))

theorem test_mem (M : I → Finset A) (x : A) : support M x ∈ tests M := by
  by_cases h : ∃ i, x ∈ M i
  · obtain ⟨i,m⟩ := h
    exact mem_insert_of_mem (mem_image_of_mem _ (mem_biUnion.mpr ⟨i,mem_univ _,m⟩))
  have empty : support M x = ∅ := by
    ext i
    simp [support,show x ∉ M i from fun m => h ⟨i,m⟩]
  rw [empty]
  exact mem_insert_self ..

theorem incidence (size : ∀ i, (M i).card ≤ k) :
    ∑ S ∈ tests M, S.card ≤ k * Fintype.card I := by
  have nonneg (i : I) : (tests M |>.filter (fun S => i ∈ S)).card ≤ k := by
    apply le_trans _ ((card_image_le (f:=support M)).trans (size i))
    apply card_le_card
    intro S h
    obtain ⟨t,m⟩ := mem_filter.mp h
    rcases mem_insert.mp t with rfl|h
    · simp at m
    obtain ⟨a,_,rfl⟩ := mem_image.mp h
    exact mem_image.mpr ⟨a,(mem_filter.mp m).2,rfl⟩
  calc
    _ = ∑ S ∈ tests M, ∑ i : I, if i ∈ S then 1 else 0 := by simp
    _ = ∑ i : I, (tests M |>.filter (fun S => i ∈ S)).card := by rw [sum_comm]; simp
    _ ≤ ∑ _ : I, k := sum_le_sum fun i _ => nonneg i
    _ = _ := by simp [mul_comm]

theorem heavy (size : ∀ i, (M i).card ≤ k) (bound : Fintype.card I ≤ a*b)
    (pos : 0 < b) : (tests M \ light I a b).card ≤ 4*a^2*k := by
  apply Nat.le_of_mul_le_mul_left _ pos
  calc
    _ = ∑ _ ∈ tests M \ light I a b, b := by simp [mul_comm]
    _ ≤ ∑ S ∈ tests M \ light I a b, 4*a*S.card := by
      apply sum_le_sum
      intro S h
      have no := (mem_sdiff.mp h).2
      simp [light] at no
      exact no.le
    _ ≤ 4*a*(k*Fintype.card I) := by
      rw [← mul_sum]
      exact Nat.mul_le_mul_left _ ((sum_le_sum_of_subset sdiff_subset).trans (incidence size))
    _ ≤ 4*a*(k*(a*b)) := by gcongr
    _ = _ := by ring

theorem distinct_tests (size : ∀ i, (M i).card ≤ k) (pos : 0 < k)
    (ha : 0 < a) (bound : Fintype.card I ≤ a*bits k) :
    (tests M).card ≤ 8*a^2*2^bits k := by
  have hb : 0 < bits k := Nat.clog_pos (by decide) (by omega)
  have h := card_le_card (show tests M ⊆ (tests M \ light I a (bits k)) ∪
      light I a (bits k) by
    intro S m
    by_cases p : S ∈ light I a (bits k)
    · exact mem_union_right _ p
    exact mem_union_left _ (mem_sdiff.mpr ⟨m,p⟩))
  have top : k+1 ≤ 2^bits k := Nat.le_pow_clog (by decide) _
  apply (h.trans ((card_union_le ..).trans
    (Nat.add_le_add (heavy size bound hb) (tiny ha bound)))).trans
  have z : 1 ≤ a^2 := Nat.one_le_pow _ a ha
  rw [show 8*a^2*2^bits k = 4*a^2*2^bits k + 4*a^2*2^bits k by ring]
  exact Nat.add_le_add (Nat.mul_le_mul_left _ (by omega)) (Nat.le_mul_of_pos_left _ (by omega))

end Knowing.Capacity
