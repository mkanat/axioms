import Inference.Descriptions

/-! Part II. How many answers can one additional comparison settle?
Partition each judge's list by prior comparability to one endpoint. -/

namespace Inference

open Finset
variable {V : Type*} {r : V → ℝ} {K : Finset (V × V)}
  {a b x y : V}

theorem Forces.symm (h : Forces r K x y) : Forces r K y x :=
  fun s hs => (h s hs).symm

private def Reach (r : V → ℝ) (K : Finset (V × V)) (a b : V) :=
  r a ≤ r b ∧ Forces r K a b

private theorem Reach.refl (x : V) : Reach r K x x :=
  ⟨le_rfl,fun _ _ => by simp [Same]⟩

private theorem Reach.trans {c : V} (h : Reach r K a b) (g : Reach r K b c) :
    Reach r K a c :=
  ⟨h.1.trans g.1,fun s hs => (h.2 s hs).trans (g.2 s hs) h.1 g.1⟩

variable [DecidableEq V]

/-- Split a newly available path at the new edge. This handles either
orientation, including a tie traversed in either direction. -/
private theorem split_path {n : ℕ} (p : Chain r (insert (x,y) K) a b n) :
    Reach r K a b ∨ (Reach r K a x ∧ Reach r K y b) ∨
      (Reach r K a y ∧ Reach r K x b) := by
  induction p with
  | start => exact .inl (.refl _)
  | @step u v n e _ he j le ih =>
    rcases mem_insert.mp he with rfl | he
    · rcases j with eq | eq <;> cases eq <;>
        rcases ih with h | ⟨h,g⟩ | ⟨h,g⟩ <;>
        first | exact .inl h | exact .inr (.inl ⟨h,.refl _⟩) | exact .inr (.inr ⟨h,.refl _⟩)
    · have step : Reach r K u v := by
        refine ⟨le, fun t ht => ?_⟩
        rcases j with rfl | rfl
        · exact ht _ he
        · exact (ht _ he).symm
      exact ih.imp (fun h => h.trans step)
        (Or.imp (fun h => ⟨h.1,h.2.trans step⟩) (fun h => ⟨h.1,h.2.trans step⟩))

omit [DecidableEq V] in
private theorem across (fresh : ¬ Forces r K x y) (new : ¬ Forces r K a b)
    (ax : Reach r K a x) (yb : Reach r K y b) : ¬ Forces r K b x := by
  intro bx
  rcases le_total (r b) (r x) with h | h
  · exact fresh (yb.trans ⟨h,bx⟩).2.symm
  · exact new (ax.trans ⟨h,bx.symm⟩).2

theorem crosses (fresh : ¬ Forces r K x y) (new : ¬ Forces r K a b)
    (after : Forces r (insert (x,y) K) a b) :
    (Forces r K a x ∧ ¬ Forces r K b x) ∨ (Forces r K b x ∧ ¬ Forces r K a x) := by
  suffices ordered : ∀ u v, r u ≤ r v → ¬ Forces r K u v → Forces r (insert (x,y) K) u v →
      (Forces r K u x ∧ ¬ Forces r K v x) ∨ (Forces r K v x ∧ ¬ Forces r K u x) by
    rcases le_total (r a) (r b) with h | h
    · exact ordered a b h new after
    · exact (ordered b a h (fun p => new p.symm) after.symm).symm
  intro u v le before known
  obtain ⟨_,_,path⟩ := (shortest_chain le (insert (x,y) K) (insert (x,y) K).card).mp
    ⟨_,Subset.rfl,le_rfl,known⟩
  rcases split_path path with h | ⟨ux,yv⟩ | ⟨uy,xv⟩
  · exact (before h.2).elim
  · exact .inl ⟨ux.2,across fresh before ux yv⟩
  · refine .inr ⟨xv.2.symm,fun ux => ?_⟩
    rcases le_total (r u) (r x) with h | h
    · exact before ((show Reach r K u x from ⟨h,ux⟩).trans xv).2
    · exact fresh ((show Reach r K x u from ⟨h,ux.symm⟩).trans uy).2

theorem list_gain (fresh : ¬ Forces r K x y) (D : Finset V) (G : Finset (Finset V))
    (gains : ∀ e ∈ G, ∃ a ∈ D, ∃ b ∈ D, e = {a,b} ∧
      ¬ Forces r K a b ∧ Forces r (insert (x,y) K) a b) :
    G.card ≤ D.card ^ 2 / 4 := by
  classical
  let A := D.filter fun v => Forces r K v x
  let B := D.filter fun v => ¬ Forces r K v x
  have sub : G ⊆ (A ×ˢ B).image fun p => ({p.1,p.2} : Finset V) := by
    intro e he
    obtain ⟨a,ha,b,hb,rfl,new,after⟩ := gains e he
    rcases crosses fresh new after with ⟨h,k⟩ | ⟨h,k⟩
    · exact mem_image.mpr ⟨(a,b), mem_product.mpr
        ⟨mem_filter.mpr ⟨ha,h⟩,mem_filter.mpr ⟨hb,k⟩⟩,rfl⟩
    · exact mem_image.mpr ⟨(b,a), mem_product.mpr
        ⟨mem_filter.mpr ⟨hb,h⟩,mem_filter.mpr ⟨ha,k⟩⟩,pair_comm ..⟩
  have h := (card_le_card sub).trans card_image_le
  rw [card_product] at h
  have size : A.card + B.card = D.card := card_filter_add_card_filter_not _
  apply h.trans
  rw [Nat.le_div_iff_mul_le (by decide : 0 < 4), ← size]
  rcases le_total A.card B.card with h | h <;> nlinarith

/-- The sum includes the new answer itself. -/
theorem gain (fresh : ¬ Forces r K x y) {I : Type*} (U : Finset I)
    (D : I → Finset V) (G : I → Finset (Finset V))
    (size : ∀ i ∈ U, (D i).card = U.card - 1)
    (gains : ∀ i ∈ U, ∀ e ∈ G i, ∃ a ∈ D i, ∃ b ∈ D i, e = {a,b} ∧
      ¬ Forces r K a b ∧ Forces r (insert (x,y) K) a b) :
    (∑ i ∈ U, (G i).card) - 1 ≤ U.card * ((U.card - 1)^2 / 4) - 1 := by
  apply Nat.sub_le_sub_right
  calc
    _ ≤ ∑ _i ∈ U, (U.card - 1)^2 / 4 := sum_le_sum fun i hi => by
      rw [← size i hi]
      exact list_gain fresh _ _ (gains i hi)
    _ = _ := by simp

end Inference
