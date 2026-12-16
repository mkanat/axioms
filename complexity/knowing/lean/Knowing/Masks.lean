import Knowing.Columns

/-!
# A short, deterministically constructible set of parity questions

Choose a vector for each position. At each step avoid differences of
the sums seen so far. There are at most K squared forbidden choices for
K candidates. All dot products with the resulting sums now suffice.
-/

noncomputable section
namespace Knowing.Batch
open Finset Matrix Cslib.Communication
open scoped Classical

variable {I G : Type} [Fintype G] [AddCommGroup G]

private theorem fresh (C : Finset (Finset I)) (big : C.card ^ 2 < Fintype.card G)
    (v : Finset I → G) : ∃ g : G, ∀ a ∈ C, ∀ b ∈ C, g ≠ v a - v b := by
  let bad := (C ×ˢ C).image (fun p => v p.1 - v p.2)
  have h : bad.card < (univ : Finset G).card := by
    have : bad.card ≤ C.card ^ 2 := card_image_le.trans (by rw [card_product,pow_two])
    exact this.trans_lt (by simpa)
  obtain ⟨g,_,hg⟩ := exists_mem_notMem_of_card_lt_card h
  exact ⟨g,fun a ha b hb e => hg (mem_image.mpr ⟨(a,b),mem_product.mpr ⟨ha,hb⟩,e.symm⟩)⟩

theorem compress [Fintype I] (C : Finset (Finset I)) (big : C.card ^ 2 < Fintype.card G) :
    ∃ c : I → G, Set.InjOn (fun a => ∑ i ∈ a, c i) ↑C := by
  have step (t : Finset I) :
      ∃ c : I → G, ∀ a ∈ C, ∀ b ∈ C,
        (∑ i ∈ t, if i ∈ a then c i else 0) = (∑ i ∈ t, if i ∈ b then c i else 0) →
          ∀ i ∈ t, i ∈ a ↔ i ∈ b := by
    induction t using Finset.induction_on with
    | empty => exact ⟨fun _ => 0,by simp⟩
    | @insert i t hi ih =>
      obtain ⟨c,h⟩ := ih
      let v := fun a : Finset I => ∑ j ∈ t, if j ∈ a then c j else 0
      obtain ⟨g,hg⟩ := fresh C big v
      let d := Function.update c i g
      have add (a : Finset I) :
          (∑ j ∈ insert i t, if j ∈ a then d j else 0) = (if i ∈ a then g else 0) + v a := by
        rw [sum_insert hi]
        have eq : d i = g := Function.update_self ..
        rw [eq]
        apply congrArg ((if i ∈ a then g else 0) + ·)
        exact sum_congr rfl fun j hj => by
          have ne : j ≠ i := fun e => hi (e ▸ hj)
          simp [d,ne]
      refine ⟨d,fun a ha b hb e j hj => ?_⟩
      rw [add,add] at e
      have same : (i ∈ a ↔ i ∈ b) ∧ v a = v b := by
        by_cases x : i ∈ a <;> by_cases y : i ∈ b <;> simp [x,y] at e ⊢
        · exact e
        · exact (hg b hb a ha (eq_sub_iff_add_eq.mpr e)).elim
        · exact (hg a ha b hb (eq_sub_iff_add_eq.mpr e.symm)).elim
        exact e
      rcases mem_insert.mp hj with rfl | hj
      · exact same.1
      exact h a ha b hb same.2 j hj
  obtain ⟨c,h⟩ := step univ
  have s (a : Finset I) : (∑ i, if i ∈ a then c i else 0) = ∑ i ∈ a, c i := by
    rw [← sum_filter]
    simp
  refine ⟨c,fun a ha b hb e => ?_⟩
  ext i
  exact h a ha b hb ((s a).trans (e.trans (s b).symm)) i (mem_univ i)

abbrev Masks (r : ℕ) := Fin r → Bool

theorem orthogonal {Y : Type} [Fintype Y] {r : ℕ} {code : Y → Masks r}
    (inj : Function.Injective code) :
    Orthogonal (fun x y => x ⬝ᵥ code y) := by
  intro a b ne
  have e := congrArg (fun A : Matrix (Masks r) (Masks r) ℝ => A (code a) (code b))
    (signMatrix_dotProduct_mul_self ℝ (ι:=Fin r))
  have d := inj.ne ne
  simp only [Matrix.mul_apply,Matrix.smul_apply,Matrix.one_apply,d,ite_false,smul_eq_mul,
    mul_zero,signMatrix_apply] at e
  simp only [signMatrix_apply]
  simpa only [dotProduct_comm (code a)] using e

end Knowing.Batch
