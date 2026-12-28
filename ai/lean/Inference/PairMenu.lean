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

def answer (p : I → E) (t : Test I) :=
  (dist (mid (p t.a) (p t.c)) (mid (p t.b) (p t.c)),
   dist (mid (p t.a) (p t.c)) (mid (p t.a) (p t.d)))

def length (p : I → E) (x : Finset I) :=
  (∑ i ∈ x, ∑ j ∈ x, dist (p i) (p j)) / 2

omit [InnerProductSpace ℝ E] in
theorem length_pair (p : I → E) {a b : I} (ne : a ≠ b) :
    length p {a,b} = dist (p a) (p b) := by
  simp [length,ne,dist_comm (p b) (p a)]

private theorem orient {x : Finset I} (size : x.card = 2) {a : I} (ha : a ∈ x) :
    ∃ b, a ≠ b ∧ x = {a,b} := by
  obtain ⟨i,j,ne,rfl⟩ := card_eq_two.mp size
  simp at ha
  rcases ha with rfl | rfl
  · exact ⟨_,ne,rfl⟩
  · exact ⟨_,ne.symm,pair_comm ..⟩

private theorem represent {x y : Finset I} (hx : x.card = 2) (hy : y.card = 2)
    (ne : x ≠ y) : ∃ t : Test I, x = {t.a,t.b} ∧ y = {t.c,t.d} := by
  obtain ⟨a,ha,out⟩ := not_subset.mp (show ¬x ⊆ y from fun s =>
    ne (eq_of_subset_of_card_le s (by omega)))
  obtain ⟨c,hc,out'⟩ := not_subset.mp (show ¬y ⊆ x from fun s =>
    ne.symm (eq_of_subset_of_card_le s (by omega)))
  obtain ⟨b,ab,rfl⟩ := orient hx ha
  obtain ⟨d,cd,rfl⟩ := orient hy hc
  simp at out out'
  exact ⟨⟨a,b,c,d,ab,cd,out.1,Ne.symm out'.2,out.2⟩,rfl,rfl⟩

/-- The compared distances have both been divided by two. -/
private theorem simulate (p : I → E) (t : Test I) :
    answer p t = (length p {t.a,t.b} / 2, length p {t.c,t.d} / 2) := by
  rw [answer, length_pair p t.ab, length_pair p t.cd, half, mid_comm (p t.a) (p t.c),
    mid_comm (p t.a) (p t.d), half]

def sameAnswer (x y : ℝ × ℝ) :=
  (x.1 ≤ x.2 ↔ y.1 ≤ y.2) ∧ (x.2 ≤ x.1 ↔ y.2 ≤ y.1)

/-- The alternative drawing may live in a different dimension. -/
theorem collection_upper [Fintype I] (p : I → E) :
    ∃ (J : Finset (Finset I × Finset I)) (tests : J → Test I),
      J.card ≤ (Fintype.card I).choose 2 - 1 ∧
      ∀ {F : Type} [NormedAddCommGroup F] [InnerProductSpace ℝ F] (q : I → F),
      (∀ j, sameAnswer (answer p (tests j)) (answer q (tests j))) →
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
    rw [simulate,simulate] at s
    change Same (length p) (length q) j.val.1 j.val.2
    rw [(h j).1,(h j).2]
    simp only [sameAnswer] at s
    unfold Same
    constructor <;> constructor <;> intro <;> grind
  have result := (all {a,b} (by simp [ab]) {c,d} (by simp [cd]) _ agree).1
  simpa only [length_pair _ ab,length_pair _ cd] using result

end Inference.Collections
