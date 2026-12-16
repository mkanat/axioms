import Knowing.TagMeasure

/-! # A spread bound with multiplicities and no loss in the spread parameter -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset Cslib.Circuits.Monotone.RealWPluck
variable {X I : Type} [DecidableEq X] {A : Finset I} {w : I → Finset X} {R D L : ℕ}

theorem tag_cap (size : ∀ i ∈ A, (w i).card ≤ D) {Z} (m : Z ∈ tagged A w L) :
    Z.card ≤ D+1 ∧ Z.toLeft.card ≤ D := by
  obtain ⟨z,h,rfl⟩ := mem_image.mp m
  have le := size z.1 (mem_product.mp h).1
  simpa [label] using le

theorem tag_mass (pos : 0 < R) (ne : A.Nonempty)
    (size : ∀ i ∈ A, (w i).card ≤ D) (law : diffuse A w R D) (e : L = R^(D+1))
    (C : Finset (X ⊕ I × Fin L)) :
    R^C.card * ((tagged A w L).filter fun Z => C ⊆ Z).card ≤ (tagged A w L).card := by
  by_cases emp : ((tagged A w L).filter fun Z => C ⊆ Z) = ∅
  · simp [emp]
  obtain ⟨Z,m⟩ := ne_empty_iff_nonempty.mp emp
  obtain ⟨hz,sub⟩ := mem_filter.mp m
  obtain ⟨sz,ls⟩ := tag_cap size hz
  rw [tag_count]
  by_cases right : ∃ j, Sum.inr j ∈ C
  · obtain ⟨j,h⟩ := right
    apply (Nat.mul_le_mul (Nat.pow_le_pow_right pos ((card_le_card sub).trans sz))
      (tag_right j h)).trans
    rw [mul_one,← e]
    exact Nat.le_mul_of_pos_left _ (card_pos.mpr ne)
  have no : C.toRight = ∅ := by
    ext j
    simp [not_exists.mp right j]
  have a := card_toLeft_add_card_toRight (u:=C)
  rw [no,card_empty,add_zero] at a
  have small : C.toLeft.card ≤ D := (card_le_card
    (show C.toLeft ⊆ Z.toLeft from fun x hx => by
      have k := sub (show Sum.inl x ∈ C by simpa using hx)
      simpa using k)).trans ls
  apply (Nat.mul_le_mul_left _ (tag_left C)).trans
  rw [← mul_assoc,← a]
  exact Nat.mul_le_mul_right _ (law _ small)

theorem tag_spread (pos : 0 < R) (ne : A.Nonempty)
    (size : ∀ i ∈ A, (w i).card ≤ D) (law : diffuse A w R D) :
    IsSpread (R:ℝ) (D+1) (tagged A w (R^(D+1))) := by
  refine ⟨card_pos.mp ?_,fun _ hz => (tag_cap size hz).1,?_⟩
  · rw [tag_count]
    exact Nat.mul_pos (card_pos.mpr ne) (pow_pos pos _)
  intro C
  rw [le_inv_mul_iff₀ (by positivity)]
  exact_mod_cast tag_mass pos ne size law rfl C

theorem weighted_hit [Fintype X] [Fintype I] (a : Noise (D+1)) (ne : A.Nonempty)
    (size : ∀ i ∈ A, (w i).card ≤ D) (law : diffuse A w a.R D) :
    1-a.eps < bernProb univ a.p (fun Y => ∃ i ∈ A, w i ⊆ Y) := by
  have h := lemma0_spread_eps a.pos a.one a.tiny (tag_spread a.scale ne size law) a.spread
  let S := (univ : Finset (X ⊕ I × Fin (a.R^(D+1))))
  have eq : S.toLeft = univ := by ext; simp [S]
  rw [← eq,← project_probability]
  apply h.trans_le
  apply bernProb_mono a.pos.le a.one
  rintro Y _ ⟨Z,hZ,sub⟩
  obtain ⟨z,m,rfl⟩ := mem_image.mp hZ
  refine ⟨z.1,(mem_product.mp m).1,?_⟩
  intro x hx
  have y := sub (inl_mem_disjSum.mpr hx)
  simpa using y

end Knowing.Packing.Local
