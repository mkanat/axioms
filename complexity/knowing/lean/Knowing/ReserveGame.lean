import Knowing.ReserveHall

/-! # Interleaved requests, inspections and releases -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {X Y : Type} [DecidableEq X] [DecidableEq Y]
    {G : Board X Y} {A A' T : Finset X} {F Z Z' : Finset Y} {p : X → Finset Y}

/-- Commit just the chosen requests, even if we used a larger
temporary matching. Other matched requests still have their witnesses. -/
theorem Near.keep (near : Near G A F T) (more : A ⊆ A')
    (small : Z' ⊆ F ∪ T.biUnion G.row)
    (safe : Batch G (T \ A') Z' p) : Room G A' Z' := by
  intro U clear size
  have far := near.fresh ((clear.mono_right more).mono_left
    (show U \ T ⊆ U from sdiff_subset))
    (disjoint_left.mpr (fun _ h => (mem_sdiff.mp h).2))
    ((card_le_card sdiff_subset).trans size)
  have here := safe.bound (show U ∩ T ⊆ T \ A' by
    intro x hx
    obtain ⟨h,k⟩ := mem_inter.mp hx
    exact mem_sdiff.mpr ⟨k,disjoint_left.mp clear h⟩)
  let B := (U \ T).biUnion G.row \ (F ∪ T.biUnion G.row)
  let C := (U ∩ T).biUnion G.row \ Z'
  have dis : Disjoint B C := by
    apply disjoint_left.mpr
    intro y hy hc
    obtain ⟨x,hx,e⟩ := mem_biUnion.mp (mem_sdiff.mp hc).1
    exact (mem_sdiff.mp hy).2
      (mem_union_right _ (mem_biUnion.mpr ⟨x,(mem_inter.mp hx).2,e⟩))
  have sub : B ∪ C ⊆ U.biUnion G.row \ Z' := by
    intro y hy
    rcases mem_union.mp hy with h|h
    · obtain ⟨a,b⟩ := mem_sdiff.mp h
      obtain ⟨x,hx,e⟩ := mem_biUnion.mp a
      exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨x,(mem_sdiff.mp hx).1,e⟩,fun m => b (small m)⟩
    · obtain ⟨a,b⟩ := mem_sdiff.mp h
      obtain ⟨x,hx,e⟩ := mem_biUnion.mp a
      exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨x,(mem_inter.mp hx).1,e⟩,b⟩
  have sum := Nat.add_le_add far here
  rw [← mul_add,card_sdiff_add_card_inter] at sum
  have bound := card_le_card sub
  rw [card_union_of_disjoint dis] at bound
  exact sum.trans bound

theorem Near.commit (near : Near G A F T) (incl : Z ⊆ F)
    (b : Batch G T Z p) {x : X} (member : x ∈ T) :
    Room G (insert x A) (Z ∪ p x) := by
  refine near.keep (subset_insert _ _) ?_ (p := p) ?_
  · intro y hy
    rcases mem_union.mp hy with h|h
    · exact mem_union_left _ (incl h)
    · exact mem_union_right _ (mem_biUnion.mpr ⟨x,member,(mem_sdiff.mp (b.good _ member h)).1⟩)
  constructor
  · exact fun y hy => b.size _ (mem_sdiff.mp hy).1
  · intro v hv y hy
    obtain ⟨h,unused⟩ := mem_sdiff.mp hv
    obtain ⟨e,free⟩ := mem_sdiff.mp (b.good _ h hy)
    exact mem_sdiff.mpr ⟨e,fun m => (mem_union.mp m).elim free
      (disjoint_left.mp (b.apart v h x member (fun eq => unused (mem_insert.mpr (.inl eq)))) hy)⟩
  · exact fun _ hu _ hv => b.apart _ (mem_sdiff.mp hu).1 _ (mem_sdiff.mp hv).1

/-- Allocate a full bundle to a request of our choice. -/
theorem Room.allocate (ok : Room G A Z) {x : X} (new : x ∉ A)
    (space : Z.card + G.D < G.e * G.K) :
    ∃ P : Finset Y, P.card = G.d ∧ P ⊆ G.row x \ Z ∧ Room G (insert x A) (Z ∪ P) := by
  have enough := (card_union_le Z (G.row x)).trans_lt (by rw [G.regular]; exact space)
  obtain ⟨T,near⟩ := close G A _ enough
  have member : x ∈ T := by
    by_contra h
    have few := near.stops x new h
    rw [inter_eq_left.mpr (subset_union_right.trans subset_union_left),G.regular] at few
    have slack := G.margin
    omega
  obtain ⟨p,b⟩ := ok.serve near.outside near.small.le
  refine ⟨p x,b.size _ member,b.good _ member,?_⟩
  exact near.commit subset_union_left b member

/-- A request for a particular position is different from a request
for a prefix. It can be left idle or served by committing one bundle
containing it. In the second case the owner is discovered here. -/
theorem Room.inspect (ok : Room G A Z) (y : Y) (space : Z.card + 1 < G.e * G.K) :
    Room G A (insert y Z) ∨ ∃ x ∉ A, ∃ P : Finset Y, P.card = G.d ∧
      P ⊆ G.row x \ Z ∧ y ∈ P ∧ Room G (insert x A) (Z ∪ P) := by
  have enough := (card_insert_le y Z).trans_lt space
  obtain ⟨T,near⟩ := close G A _ enough
  obtain ⟨p,b⟩ := ok.serve near.outside near.small.le
  by_cases h : ∃ x ∈ T, y ∈ p x
  · obtain ⟨x,hx,hy⟩ := h
    exact Or.inr ⟨x,disjoint_left.mp near.outside hx,p x,b.size _ hx,b.good _ hx,hy,
      near.commit (subset_insert _ _) b hx⟩
  left
  apply near.keep Subset.rfl subset_union_left (p := p)
  constructor
  · exact fun x hx => b.size _ (mem_sdiff.mp hx).1
  · intro x hx v hv
    have hit := (mem_sdiff.mp hx).1
    obtain ⟨e,free⟩ := mem_sdiff.mp (b.good _ hit hv)
    refine mem_sdiff.mpr ⟨e,fun bad => ?_⟩
    rcases mem_insert.mp bad with rfl|old
    · exact h ⟨x,hit,hv⟩
    · exact free old
  · exact fun _ hu _ hv => b.apart _ (mem_sdiff.mp hu).1 _ (mem_sdiff.mp hv).1

/-- Releasing a request returns exactly the positions needed to
handle its presence in a future test of the Hall condition. -/
theorem Room.release {x : X} {P : Finset Y} (after : Room G (insert x A) (Z ∪ P))
    (count : P.card = G.d) (good : P ⊆ G.row x \ Z) : Room G A Z := by
  intro U clear small
  by_cases hit : x ∈ U
  · let R := (U.erase x).biUnion G.row \ (Z ∪ P)
    have rest := after (U.erase x)
      (disjoint_insert_right.mpr ⟨notMem_erase _ _,clear.mono_left (erase_subset _ _)⟩)
      (card_erase_le.trans small)
    have bound := card_le_card (show P ∪ R ⊆ U.biUnion G.row \ Z by
      intro y hy
      rcases mem_union.mp hy with h|h
      · obtain ⟨e,free⟩ := mem_sdiff.mp (good h)
        exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨x,hit,e⟩,free⟩
      · obtain ⟨a,b⟩ := mem_sdiff.mp h
        obtain ⟨u,hu,e⟩ := mem_biUnion.mp a
        exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨u,(mem_erase.mp hu).2,e⟩,
          fun m => b (mem_union_left _ m)⟩)
    have apart : Disjoint P R := disjoint_left.mpr fun _ hp hr =>
      (mem_sdiff.mp hr).2 (mem_union_right _ hp)
    rw [card_union_of_disjoint apart,count] at bound
    have eq := congrArg (G.d * ·) (card_erase_add_one hit)
    rw [mul_add,mul_one,add_comm] at eq
    exact eq ▸ (Nat.add_le_add_left rest G.d).trans bound
  · exact (after U (disjoint_insert_right.mpr ⟨hit,clear⟩) small).trans
      (card_le_card (sdiff_subset_sdiff Subset.rfl subset_union_left))

end Knowing.CoreGap
