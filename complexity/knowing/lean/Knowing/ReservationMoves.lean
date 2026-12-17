import Knowing.ReservationState

/-! # Adding positions and dropping requests without changing any observations -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {X Y : Type} [DecidableEq X] [DecidableEq Y]
    {G : Board X Y} {Q U : Finset Y} {p : Stocks X Y}

theorem Stage.grow (st : Stage G Q p) (A : Finset X)
    (space : (p.active ∪ A).card*G.D + Q.card + G.D < G.e*G.K) :
    ∃ t, Stage G Q t ∧ Keeps Q p t ∧ t.active = p.active ∪ A := by
  induction A using Finset.induction_on with
  | empty => exact ⟨p,st,Keeps.self ..,by simp⟩
  | @insert x A _ ih =>
    have sub : p.active ∪ A ⊆ p.active ∪ insert x A :=
      union_subset_union_right (subset_insert _ _)
    obtain ⟨t,good,keep,size⟩ := ih (lt_of_le_of_lt (by gcongr) space)
    by_cases h : x ∈ t.active
    · have cover : p.active ∪ insert x A = t.active := by
        rw [union_insert,← size,insert_eq_of_mem h]
      exact ⟨t,good,keep,cover.symm⟩
    have room : (t.blocked Q).card + G.D < G.e*G.K := by
      apply lt_of_le_of_lt _ space
      refine (Nat.add_le_add_right good.cost _).trans ?_
      rw [size]
      gcongr
    obtain ⟨P,c,e,ok⟩ := good.room.allocate h room
    obtain ⟨fresh,stay⟩ := good.add h c e ok
    exact ⟨t.add x P,fresh,keep.trans stay Subset.rfl,by simp [Stocks.add,size]⟩

omit [DecidableEq X] in
theorem Stage.watch (st : Stage G Q p) {y : Y}
    (room : Room G p.active (insert y (p.blocked Q))) : Stage G (insert y Q) p :=
  ⟨st.legal,by simpa only [Stocks.blocked,insert_union] using room⟩

theorem Stage.look (st : Stage G Q p) (y : Y) (space : (p.blocked Q).card+1 < G.e*G.K) :
    ∃ t, Stage G (insert y Q) t ∧ Keeps Q p t ∧ t.active ⊆ p.active ∪ t.owners y := by
  rcases st.room.inspect y space with idle|⟨x,new,P,count,good,served,ok⟩
  · exact ⟨p,st.watch idle,Keeps.self ..,subset_union_left⟩
  obtain ⟨ready,same⟩ := st.add new count good ok
  have own : y ∈ (p.add x P).slots x := by simp [Stocks.add,served]
  have hit : y ∈ (p.add x P).blocked Q :=
    mem_union_right _ (mem_biUnion.mpr ⟨x,mem_insert_self ..,own⟩)
  refine ⟨p.add x P,ready.watch (by rw [insert_eq_of_mem hit]; exact ready.room),same,?_⟩
  intro v hv
  rcases mem_insert.mp hv with rfl|h
  · exact mem_union_right _ (mem_filter.mpr ⟨mem_insert_self ..,own⟩)
  · exact mem_union_left _ h

omit [DecidableEq X] in
theorem Room.fewer {A : Finset X} (ok : Room G A Q) (le : U ⊆ Q) : Room G A U :=
  fun T dis small => (ok T dis small).trans (card_le_card (sdiff_subset_sdiff Subset.rfl le))

/-- Any forgotten request has no occupied position among those we
keep watching. Give its entire set of positions back to the board. -/
theorem Stage.drop (st : Stage G Q p) {U : Finset Y} (sub : U ⊆ Q)
    {A : Finset X} (part : A ⊆ p.active) (owners : ∀ y ∈ U, p.owners y ⊆ A) :
    Stage G U ⟨A,p.slots⟩ ∧ Keeps U ⟨A,p.slots⟩ p := by
  have safe : Batch G A ∅ p.slots := ⟨fun _ h => st.legal.size _ (part h),
    fun _ h => st.legal.good _ (part h),
    fun _ h _ k => st.legal.apart _ (part h) _ (part k)⟩
  have room (B : Finset X) (hB : B ⊆ p.active) :
      Room G (B ∪ A) (U ∪ (B ∪ A).biUnion p.slots) →
      Room G A (U ∪ A.biUnion p.slots) := by
    induction B using Finset.induction_on with
    | empty => simp
    | @insert x B new ih =>
      rw [insert_union]
      intro after
      have inside := hB (mem_insert_self ..)
      apply ih ((subset_insert _ _).trans hB)
      by_cases h : x ∈ A
      · rwa [insert_eq_of_mem (mem_union_right _ h)] at after
      rw [biUnion_insert,union_left_comm,union_comm (p.slots x)] at after
      apply after.release (st.legal.size x inside)
      intro y hy
      refine mem_sdiff.mpr ⟨(mem_sdiff.mp (st.legal.good x inside hy)).1,?_⟩
      intro used
      rcases mem_union.mp used with m|m
      · exact h (owners _ m (mem_filter.mpr ⟨inside,hy⟩))
      obtain ⟨v,hv,e⟩ := mem_biUnion.mp m
      have ne : x ≠ v := by
        rintro rfl
        exact (mem_union.mp hv).elim new h
      exact disjoint_left.mp (st.legal.apart _ inside v
        ((union_subset ((subset_insert _ _).trans hB) part) hv) ne) hy e
  refine ⟨⟨safe,room p.active Subset.rfl ?_⟩,part,fun _ _ => rfl,?_⟩
  · rw [union_eq_left.mpr part]
    exact st.room.fewer (union_subset_union_left sub)
  · intro y hy
    apply Subset.antisymm
    · intro x hx
      exact mem_filter.mpr ⟨owners y hy hx,(mem_filter.mp hx).2⟩
    · intro x hx
      exact mem_filter.mpr ⟨part (mem_filter.mp hx).1,(mem_filter.mp hx).2⟩

end Knowing.CoreGap
