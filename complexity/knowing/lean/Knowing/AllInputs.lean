import Knowing.ShortValues

/-! # One positive input with short certificates for every incoming real value -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q K t k : ℕ} {J : Finset I} {P : I → Finset X} {g : Value X}
    {f : Fin k → Value X}

omit [Fintype I] in
theorem sum_limits (cost : Fin k → I → ℕ) (ne : J.Nonempty)
    (pos : 0 < K) (enough : 2*k ≤ K*D)
    (le : ∀ e, K*(∑ i ∈ J, cost e i) ≤ 2*J.card) :
    ∃ i ∈ J, (∑ e, cost e i) ≤ D := by
  have total : K * (∑ i ∈ J, ∑ e, cost e i) ≤ J.card*(K*D) := by
    rw [sum_comm,mul_sum]
    apply (sum_le_sum (fun e _ => le e)).trans
    rw [sum_const,smul_eq_mul,card_univ,Fintype.card_fin]
    exact (show k * (2 * J.card) = J.card * (2*k) by ring).trans_le (Nat.mul_le_mul_left _ enough)
  obtain ⟨i,m,low⟩ := J.exists_min_image (fun i => ∑ e, cost e i) ne
  have b := Nat.mul_le_mul_left K (sum_le_sum (fun j u => low j u))
  rw [sum_const,smul_eq_mul,mul_left_comm] at b
  exact ⟨i,m,Nat.le_of_mul_le_mul_left (Nat.le_of_mul_le_mul_left
    (b.trans total) (card_pos.mpr ne)) pos⟩

omit [Fintype X] [Fintype I] in
theorem fixed_part (good : thin t g) (C : Finset X) :
    thin t (fun W => g (C ∪ W)) := by
  refine ⟨fun _ _ sub => good.1 (union_subset_union Subset.rfl sub),?_⟩
  intro W
  obtain ⟨T,s,h,le⟩ := good.2 (C ∪ W)
  refine ⟨T \ C,?_,(card_le_card sdiff_subset).trans h,le.trans (good.1 ?_)⟩
  · intro x hx
    obtain ⟨m,n⟩ := mem_sdiff.mp hx
    exact (mem_union.mp (s m)).resolve_left n
  intro x hx
  by_cases hc : x ∈ C
  · exact mem_union_left _ hc
  exact mem_union_right _ (mem_sdiff.mpr ⟨hx,hc⟩)

def combine {Ω : Type} (F : (Fin k → ℝ) → ℝ) (f : Fin k → Ω → ℝ) (W : Ω) :=
  F fun e => f e W

theorem simultaneous (a : Noise (D+1)) (good : ∀ e, thin t (f e)) (width : t ≤ D)
    (flat : diffuse J P Q D) (scale : K*a.R ≤ Q) (big : 2 ≤ K)
    (ne : J.Nonempty) (enough : 2*k ≤ K*D) :
    ∃ i ∈ J, ∃ U ⊆ P i, U.card ≤ D ∧
       ∀ e, force a.p 1 a.eps (cut (f e) (f e (P i))) U := by
  choose T hit bound using fun e => average a (good e) width flat scale big
  obtain ⟨i,m,small⟩ :=
    sum_limits (fun e i => (T e i).card) ne (by omega) enough bound
  let U := univ.biUnion (fun e => T e i)
  refine ⟨i,m,U,biUnion_subset.mpr (fun e _ => (hit e i).1),
    card_biUnion_le.trans small,?_⟩
  intro e
  have s : T e i ⊆ U := subset_biUnion_of_mem (fun e => T e i) (mem_univ e)
  exact extend_force a.pos.le a.one (hit e i).2.2 (fun _ =>
    cut_mono (good e).1 _ (union_subset_union s Subset.rfl))

end Knowing.Packing.Local
