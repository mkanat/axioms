import Knowing.WrongReply
import Mathlib.Data.Finset.SymmDiff

/-!
# Finding pivot positions without materializing the cube

The span of a subset of positions is a bounded table of labels.
A new independent column doubles it. Once the span is full, every
choice of the other bits has a unique completion to any given label.
-/

noncomputable section
namespace Knowing.Hash
open Finset
open scoped Classical symmDiff

variable {I G : Type} [AddCommGroup G] (two : ∀ x : G, x+x=0)
  (c : I → G)

def span (s : Finset I) := s.powerset.image (value c)
def shift (s : Finset G) (z : G) := s.image (z + ·)

theorem member {z : G} {s : Finset I} :
    z ∈ span c s ↔ ∃ a ⊆ s, value c a = z := by simp [span]

include two

theorem plus (a b : Finset I) : value c (a ∆ b) = value c a + value c b := by
  have e : a ∆ b = (a ∪ b) \ (a ∩ b) := by
    ext i
    simp only [mem_symmDiff,mem_sdiff,mem_union,mem_inter]
    tauto
  have sub : a ∩ b ⊆ a ∪ b := inter_subset_left.trans subset_union_left
  unfold value
  rw [e,← sum_union_inter,← sum_sdiff sub,add_assoc,two,add_zero]

theorem closed {s : Finset I} {x y : G} (a : x ∈ span c s) (b : y ∈ span c s) :
    x+y ∈ span c s := by
  obtain ⟨u,hu,rfl⟩ := (member c).mp a
  obtain ⟨v,hv,rfl⟩ := (member c).mp b
  exact (member c).mpr ⟨u ∆ v,symmDiff_subset_union.trans (union_subset hu hv),plus two c _ _⟩

theorem apart (s : Finset I) {z : G} (miss : z ∉ span c s) :
    Disjoint (span c s) (shift (span c s) z) := by
  refine disjoint_left.mpr fun _ h hx => ?_
  obtain ⟨v,hv,rfl⟩ := mem_image.mp hx
  have hz := closed two c h hv
  rw [add_assoc,two,add_zero] at hz
  exact miss hz

omit two in
theorem shift_card (s : Finset G) (z : G) : (shift s z).card = s.card :=
  card_image_of_injective s (fun _ _ => add_left_cancel)

theorem full_rank [Fintype G] (s : Finset I) (large : Fintype.card G < 2*(span c s).card) :
    span c s = univ := by
  refine eq_univ_of_forall fun z => ?_
  by_contra miss
  have le := card_le_univ (span c s ∪ shift (span c s) z)
  rw [card_union_of_disjoint (apart two c s miss),shift_card] at le
  omega

theorem grow (i : I) (s : Finset I) :
    span c (insert i s) = span c s ∪ shift (span c s) (c i) := by
  apply Subset.antisymm
  · intro z hz
    obtain ⟨a,ha,rfl⟩ := (member c).mp hz
    by_cases hi : i ∈ a
    · have sub : a.erase i ⊆ s := fun j hj =>
        (mem_insert.mp (ha (mem_erase.mp hj).2)).resolve_left (mem_erase.mp hj).1
      exact mem_union.mpr (.inr (mem_image.mpr
        ⟨_,(member c).mpr ⟨a.erase i,sub,rfl⟩,add_sum_erase _ c hi⟩))
    exact mem_union.mpr (.inl ((member c).mpr
      ⟨a,fun j hj => (mem_insert.mp (ha hj)).resolve_left (by
        rintro rfl
        exact hi hj),rfl⟩))
  have sub : span c s ⊆ span c (insert i s) :=
    image_mono _ (powerset_mono.mpr (subset_insert _ _))
  apply union_subset sub
  intro z hz
  obtain ⟨v,hv,rfl⟩ := mem_image.mp hz
  exact closed two c ((member c).mpr ⟨{i},by simp,by simp [value]⟩) (sub hv)

omit two in
def pivots : List I → Finset I
  | [] => ∅
  | i::l =>
    let p := pivots l
    if c i ∈ span c p then p else insert i p

theorem eliminate (l : List I) :
    span c (pivots c l) = span c l.toFinset ∧
    (span c (pivots c l)).card = 2^(pivots c l).card := by
  induction l with
  | nil => simp [pivots,span]
  | cons i l ih =>
    let p := pivots c l
    rw [pivots,List.toFinset_cons,grow two,← ih.1]
    dsimp only
    split
    next h =>
      have sub : shift (span c p) (c i) ⊆ span c p := by
        intro z hz
        obtain ⟨v,hv,rfl⟩ := mem_image.mp hz
        exact closed two c h hv
      exact ⟨(union_eq_left.mpr sub).symm,ih.2⟩
    next miss =>
      have fresh : i ∉ p := fun hi =>
        miss ((member c).mpr ⟨{i},singleton_subset_iff.mpr hi,by simp [value]⟩)
      rw [grow two,card_union_of_disjoint (apart two c p miss),shift_card,
        ih.2,card_insert_of_notMem fresh,pow_succ,mul_two]
      exact ⟨rfl,rfl⟩


omit two in
theorem independent (p : Finset I) (h : (span c p).card = 2^p.card) :
    Set.InjOn (value c) ↑p.powerset := by
  apply card_image_iff.mp
  rw [card_powerset]; exact h

end Knowing.Hash
