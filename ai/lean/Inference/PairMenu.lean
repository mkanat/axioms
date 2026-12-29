import Inference.Collections
import Inference.Descriptions

/-! One simple Collection question per consecutive pair in the full
Ordering. Orient the endpoints so all three participants are genuine
two-Entity Collections, even when the two differences meet. -/

noncomputable section
namespace Inference.Collections

open Finset
variable {I E : Type} [DecidableEq I] [NormedAddCommGroup E] [InnerProductSpace ℝ E]

structure Test (I : Type) where
  a : I
  b : I
  c : I
  d : I
  ab : a ≠ b
  cd : c ≠ d
  ac : a ≠ c
  bc : b ≠ c
  ad : a ≠ d

/-- The distance from the judge AC to the Collection with the given endpoints.
The test compares BC with AD. -/
def score (p : I → E) (t : Test I) (e : I × I) :=
  dist (mid (p t.a) (p t.c)) (mid (p e.1) (p e.2))

def length (p : I → E) (x : Finset I) :=
  (∑ i ∈ x, ∑ j ∈ x, dist (p i) (p j)) / 2

omit [InnerProductSpace ℝ E] in
theorem length_pair (p : I → E) {a b : I} (ne : a ≠ b) :
    length p {a,b} = dist (p a) (p b) := by
  simp [length,ne,dist_comm (p b) (p a)]

private theorem represent {x y : Finset I} (hx : x.card = 2) (hy : y.card = 2)
    (ne : x ≠ y) : ∃ t : Test I, x = {t.a,t.b} ∧ y = {t.c,t.d} := by
  obtain ⟨a,ha,out⟩ := not_subset.mp (show ¬x ⊆ y from fun s =>
    ne (eq_of_subset_of_card_le s (by omega)))
  obtain ⟨c,hc,out'⟩ := not_subset.mp (show ¬y ⊆ x from fun s =>
    ne.symm (eq_of_subset_of_card_le s (by omega)))
  obtain ⟨b,ab,rfl⟩ := pair_of_mem hx ha
  obtain ⟨d,cd,rfl⟩ := pair_of_mem hy hc
  simp at out out'
  exact ⟨⟨a,b,c,d,ab,cd,out.1,Ne.symm out'.2,out.2⟩,rfl,rfl⟩

/-- The compared distances have both been divided by two. -/
private theorem simulate (p : I → E) (t : Test I) :
    score p t (t.b,t.c) = length p {t.a,t.b} / 2 ∧
    score p t (t.a,t.d) = length p {t.c,t.d} / 2 := by
  rw [length_pair p t.ab, length_pair p t.cd]
  refine ⟨half .., ?_⟩
  rw [score, mid_comm (p t.a) (p t.c), mid_comm (p t.a) (p t.d), half]

/-- The alternative drawing may live in a different dimension. -/
theorem collection_upper [Fintype I] (p : I → E) :
    ∃ (J : Finset (Finset I × Finset I)) (tests : J → Test I),
      J.card ≤ (Fintype.card I).choose 2 - 1 ∧
      ∀ {F : Type} [NormedAddCommGroup F] [InnerProductSpace ℝ F] (q : I → F),
      (∀ j, Same (score p (tests j)) (score q (tests j))
        ((tests j).b,(tests j).c) ((tests j).a,(tests j).d)) →
      ∀ a b c d : I, a ≠ b → c ≠ d →
        (dist (p a) (p b) ≤ dist (p c) (p d) ↔ dist (q a) (q b) ≤ dist (q c) (q d)) := by
  obtain ⟨J,bound,legal,all⟩ := neighbors (length p) (univ.powersetCard 2)
  have rep (j : J) := represent (mem_powersetCard.mp (legal _ j.property).1).2
    (mem_powersetCard.mp (legal _ j.property).2.1).2 (legal _ j.property).2.2
  choose tests h using rep
  refine ⟨J,tests,by simpa using bound,?_⟩
  intro F _ _ q same a b c d ab cd
  have agree : Agrees (length p) (length q) J := by
    intro e he
    let j : J := ⟨e,he⟩
    have s := same j
    obtain ⟨p1,p2⟩ := simulate p (tests j)
    obtain ⟨q1,q2⟩ := simulate q (tests j)
    rw [Same,p1,p2,q1,q2] at s
    change Same (length p) (length q) j.val.1 j.val.2
    rw [(h j).1,(h j).2]
    unfold Same
    constructor <;> constructor <;> intro <;> grind
  have result := (all {a,b} (by simp [ab]) {c,d} (by simp [cd]) _ agree).1
  simpa only [length_pair _ ab,length_pair _ cd] using result

end Inference.Collections
