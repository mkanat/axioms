import Reverse.Basic

/-! Extend two disjoint spanning trees simultaneously by adding two
different comparisons incident to a new difference. -/

namespace Reverse
open Finset Inference

theorem sort_ne {x y : V} (h : x ≠ y) : x.sort (· ≤ ·) ≠ y.sort (· ≤ ·) := by
  intro eq
  apply h
  simpa using congrArg List.toFinset eq

theorem oriented {D : Finset V} {x y : V} (hx : x ∈ D) (hy : y ∈ D)
    (ne : x ≠ y) (hit : ¬ Disjoint x y) : ∃ e ∈ questions D, Joins e x y := by
  rcases lt_or_gt_of_ne (sort_ne ne) with h | h
  · exact ⟨(x,y),mem_filter.mpr ⟨mem_product.mpr ⟨hx,hy⟩,h,hit⟩, Or.inl rfl⟩
  · exact ⟨(y,x),mem_filter.mpr ⟨mem_product.mpr ⟨hy,hx⟩,h,fun h => hit h.symm⟩, Or.inr rfl⟩

theorem DoubleTree.singleton (x : V) : DoubleTree {x} := by
  have h (M : Finset Q) : Connected {x} M := by
    intro S _ a ha hs b hb
    rwa [mem_singleton.mp hb, ← mem_singleton.mp ha]
  exact ⟨singleton_nonempty _, ∅,empty_subset _,by simp,h _,h _⟩

theorem extend_connected {D : Finset V} {K L : Finset Q} (c : Connected D K)
    (sub : K ⊆ L) {x u : V} (hu : u ∈ D) {e : Q} (he : e ∈ L)
    (j : Joins e x u) : Connected (insert x D) L := by
  intro S cl a ha hs b hb
  have base : D ⊆ S := by
    have cl' : Closed (fun _ => 0) K S := fun f hf => cl f (sub hf)
    rcases mem_insert.mp ha with rfl | h
    · exact c _ cl' _ hu (cl _ he _ _ j hs le_rfl)
    exact c _ cl' _ h hs
  rcases mem_insert.mp hb with rfl | h
  · exact cl _ he _ _ (Or.symm j) (base hu) le_rfl
  exact base h

theorem DoubleTree.insert {D : Finset V} (h : DoubleTree D) {u v x : V}
    (hu : u ∈ D) (hv : v ∈ D) (ne : u ≠ v) (fresh : x ∉ D)
    (xu : ¬ Disjoint x u) (xv : ¬ Disjoint x v) : DoubleTree (insert x D) := by
  obtain ⟨_,K,sub,size,con,con'⟩ := h
  have hx := mem_insert_self x D
  obtain ⟨e,he,j⟩ := oriented hx (mem_insert_of_mem hu) (by rintro rfl; contradiction) xu
  obtain ⟨f,hf,k⟩ := oriented hx (mem_insert_of_mem hv) (by rintro rfl; contradiction) xv
  have notOld {i z} (join : Joins i x z) : i ∉ questions D := by
    intro hi
    have h := ends hi
    rcases join with rfl | rfl
    · exact fresh h.1
    · exact fresh h.2
  have uniq : f ≠ e := by
    rintro rfl
    unfold Joins at j k
    grind
  have mono := questions_mono (subset_insert x D)
  refine ⟨⟨x,hx⟩,Insert.insert e K,insert_subset he (sub.trans mono),?_,
    extend_connected con (subset_insert _ _) hu (mem_insert_self _ _) j,?_⟩
  · rw [card_insert_of_notMem (mt (@sub e) (notOld j)),card_insert_of_notMem fresh,size]
  apply extend_connected con' _ hv (e := f) _ k
  · intro g hg
    obtain ⟨a,b⟩ := mem_sdiff.mp hg
    exact mem_sdiff.mpr ⟨mono a,fun h => (mem_insert.mp h).elim
      (fun eq => notOld j (eq ▸ a)) b⟩
  · exact mem_sdiff.mpr ⟨hf, fun h => (mem_insert.mp h).elim uniq (mt (@sub f) (notOld k))⟩

end Reverse
