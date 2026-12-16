import Knowing.TupleCover
import Knowing.TableDraw

/-! # Finding a core with a spread family of remainders -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {X : Type} [DecidableEq X] [Fintype X]
  {H : Finset (Finset X)} {C : Finset X} {R D : ℕ}

def above (H : Finset (Finset X)) (C : Finset X) :=
  H.filter fun W => C ⊆ W

def leftOver (H : Finset (Finset X)) (C : Finset X) :=
  (above H C).image fun W => W \ C

omit [Fintype X] in
theorem same_count (H : Finset (Finset X)) (C : Finset X) :
    (leftOver H C).card = (above H C).card := by
  apply card_image_of_injOn
  intro A ha B hb eq
  dsimp only at eq
  have u : C ⊆ A := (mem_filter.mp ha).2
  have v : C ⊆ B := (mem_filter.mp hb).2
  rw [← sdiff_union_of_subset u,eq,sdiff_union_of_subset v]

def peak (R : ℕ) (H : Finset (Finset X)) (C : Finset X) :=
  ∀ S : Finset X, R^S.card * (above H S).card ≤ R^C.card * (above H C).card

theorem get_peak (R : ℕ) (H : Finset (Finset X)) :
    ∃ C, peak R H C := by
  obtain ⟨C,_,g⟩ := univ.exists_max_image
    (fun C : Finset X => R^C.card * (above H C).card) univ_nonempty
  exact ⟨C,fun S => g S (mem_univ _)⟩

omit [Fintype X] in
theorem peak.bound (max : peak R H C) : H.card ≤ R^C.card * (above H C).card := by
  simpa [above] using max ∅

omit [Fintype X] in
theorem peak.opening (max : peak R H C) (h : H.Nonempty) : (above H C).Nonempty := by
  have pos := (card_pos.mpr h).trans_le max.bound
  exact card_pos.mp (Nat.pos_of_mul_pos_left pos)

omit [Fintype X] in
theorem peak.link (max : peak R H C) (pos : 0 < R) (T : Finset X) :
    R^T.card * (above (leftOver H C) T).card ≤ (above H C).card := by
  by_cases no : above (leftOver H C) T = ∅
  · simp [no]
  have dis : Disjoint C T := by
    obtain ⟨W,hw⟩ := ne_empty_iff_nonempty.mp no
    obtain ⟨hl,sub⟩ := mem_filter.mp hw
    obtain ⟨U,_,rfl⟩ := mem_image.mp hl
    exact disjoint_left.mpr fun _ hc ht => (mem_sdiff.mp (sub ht)).2 hc
  have sub : above (leftOver H C) T ⊆ (above H (C ∪ T)).image (fun W => W \ C) := by
    intro W hw
    obtain ⟨hl,t⟩ := mem_filter.mp hw
    obtain ⟨U,hu,rfl⟩ := mem_image.mp hl
    obtain ⟨v,c⟩ := mem_filter.mp hu
    exact mem_image.mpr ⟨U,mem_filter.mpr ⟨v,union_subset c (t.trans sdiff_subset)⟩,rfl⟩
  have eq := max (C ∪ T)
  rw [card_union_of_disjoint dis,pow_add,mul_assoc] at eq
  exact (Nat.mul_le_mul_left _ ((card_le_card sub).trans card_image_le)).trans
    (Nat.le_of_mul_le_mul_left eq (pow_pos pos _))

omit [Fintype X] in
theorem peak.spread (max : peak R H C) (pos : 0 < R) (ne : H.Nonempty)
    (size : ∀ W ∈ H, W.card ≤ D) : IsSpread (R:ℝ) D (leftOver H C) := by
  refine ⟨(max.opening ne).image _,?_,?_⟩
  · intro W hw
    obtain ⟨U,hu,rfl⟩ := mem_image.mp hw
    exact (card_le_card sdiff_subset).trans (size U (mem_filter.mp hu).1)
  intro S
  rw [same_count,le_inv_mul_iff₀ (by positivity)]
  exact_mod_cast max.link pos S

end Knowing.Packing.Smaller
