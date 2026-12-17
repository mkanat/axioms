import Knowing.RetainedChoice

/-! # Allow one exceptional child in a retained maximum clique -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

variable {I D P R X : Type} [Fintype I] [Fintype D] [Zero P] {k : ℕ}
    {U : Index D → X → X → Prop} {f : I → D → P → P}
    {g : I → D → P} {mark : Index D → X → I}

def complete (U : X → X → Prop) (k : ℕ) (keep : X → Prop) :=
  ∃ W, compatible U W ∧ W.card = k ∧ ∀ x ∈ W, keep x

theorem layer_full {keep : Layer I D P R X k → Prop}
    (enough : plenty (fun s => keep (.inr s)))
    (t : Index D)
    (live : ∀ j, j ≠ t → complete (U j) k
      (fun x => keep (.inl (j,x)) ∧ survives f g mark t (j,x))) :
    complete (lift U f g mark R k) (amount I D k) keep := by
  let J := univ.erase t
  have all (j) (hj : j ∈ J) := live _ (mem_erase.mp hj).1
  unfold complete at all
  choose! W cl size safe using all
  obtain ⟨C,cok,num,loc⟩ := fill_copies cl size
  obtain ⟨V,vok,vc,ret,see⟩ := pick_all t f g mark enough
  have chosen (z) (hz : z ∈ C) := safe _ (loc _ hz).1 _ (loc _ hz).2
  refine ⟨C.disjSum V,joined_iff.mpr ⟨cok,vok,fun _ hz => see _ (chosen _ hz).2⟩,?_,?_⟩
  · have eq : J.card+1 = Fintype.card (Index D) :=
      (card_erase_add_one (mem_univ t)).trans card_univ
    rw [card_disjSum,num,vc,amount,← eq]
    ring
  rintro (z|s) h
  · exact (chosen _ (inl_mem_disjSum.mp h)).1
  exact ret _ (inr_mem_disjSum.mp h)

theorem recover [Nonempty D] {keep : Layer I D P R X k → Prop}
    (enough : plenty (fun s => keep (.inr s)))
    {bad : Finset (Index D)} (few : bad.card ≤ 1)
    (live : ∀ j ∉ bad, ∀ t, j ≠ t → complete (U j) k
      (fun x => keep (.inl (j,x)) ∧ survives f g mark t (j,x))) :
    complete (lift U f g mark R k) (amount I D k) keep := by
  obtain ⟨t,ok⟩ : ∃ t, ∀ j ∈ bad, j = t := by
    rcases bad.eq_empty_or_nonempty with eq|⟨z,hz⟩
    · exact ⟨Classical.arbitrary _,by simp [eq]⟩
    exact ⟨z,fun _ hj => card_le_one_iff.mp few hj hz⟩
  exact layer_full enough t fun j ne => live _ (fun h => ne (ok _ h)) _ ne

end Knowing.RetainedClique
