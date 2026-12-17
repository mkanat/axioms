import ReasonProblem.Diagrams.GrammarTest

/-! The three distinct representatives really come from the participants. A tie
answers a permissible comparison in both orders. Distinguishability uses a
common pair of alternatives. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

def Different (i j k : Sign) := i ≠ j ∧ i ≠ k ∧ j ≠ k
def Reps (p x y : Sign) := ∃ i j k, Uses p i ∧ Uses x j ∧ Uses y k ∧ Different i j k

def Ask (s p x y : Sign) :=
  Form s p ∧ Form s x ∧ Form s y ∧ ¬Same s p x ∧ ¬Same s p y ∧ ¬Same s x y ∧ Reps p x y

abbrev Row := Sign → Prop
def Weak (r : Row) (p x y : Sign) := r (fork p (fork x y))
def Strict (r : Row) (p x y : Sign) := Weak r p x y ∧ ¬Weak r p y x
def Distinguish (s : Sign) (r : Row) (p q : Sign) :=
  ∃ x y, Ask s p x y ∧ Ask s q x y ∧ ¬(Weak r p x y ↔ Weak r q x y)

theorem existing {s p x y : Sign} (h : Ask s p x y) :
    ∃ i j k, Listed s i ∧ Listed s j ∧ Listed s k ∧ Different i j k := by
  obtain ⟨a,b,c,_,_,_,i,j,k,u,v,w,d⟩ := h
  exact ⟨i,j,k,a.existing u,b.existing v,c.existing w,d⟩

variable {N V : Type} (ρ : N → Sign) (δ : Assign V) (em : ClassicalCases)

theorem weakAt (r : V) (p x y : Term N) :
    sat ρ δ (weak r p x y) ↔ Weak (δ r) (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) :=
  Iff.rfl

theorem strictAt (r : V) (p x y : Term N) :
    sat ρ δ (strict r p x y) ↔ Strict (δ r) (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) :=
  Iff.rfl

theorem distinctAt (i j k : Term N) :
    sat ρ δ (distinct i j k) ↔ Different (givenAt ρ i) (givenAt ρ j) (givenAt ρ k) :=
  Iff.rfl

theorem repsAt (p x y i j k : Term N) :
    sat ρ δ (representatives p x y i j k) ↔
    Uses (givenAt ρ p) (givenAt ρ i) ∧ Uses (givenAt ρ x) (givenAt ρ j) ∧
    Uses (givenAt ρ y) (givenAt ρ k) ∧ Different (givenAt ρ i) (givenAt ρ j) (givenAt ρ k) :=
  and_congr (contributesAt ρ δ p i) (and_congr (contributesAt ρ δ x j)
    (and_congr (contributesAt ρ δ y k) (distinctAt ρ δ i j k)))

theorem parallel {p q u v : Prop} (l : p ↔ q) (r : u ↔ v) : (p ↔ u) ↔ (q ↔ v) :=
  ⟨fun k => l.symm.trans (k.trans r),fun k => l.trans (k.trans r.symm)⟩

include em

theorem representedAt (p x y : Term N) :
    sat ρ δ (represented p x y) ↔ Reps (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) := by
  unfold represented Reps
  apply (someAt _ _ em _).trans
  apply exists_congr
  intro i
  apply (someAt _ _ em _).trans
  apply exists_congr
  intro j
  apply (someAt _ _ em _).trans
  apply exists_congr
  intro k
  apply (repsAt _ _ _ _ _ _ _ _).trans
  simp only [up3,up2,shifted]
  exact Iff.rfl

theorem askAt (s p x y : Term N) :
    sat ρ δ (ask s p x y) ↔ Ask (givenAt ρ s) (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) :=
  and_congr (namesAt ρ δ s p) (and_congr (namesAt ρ δ s x)
    (and_congr (namesAt ρ δ s y) (and_congr (not_congr (identifiesAt ρ δ s p x))
    (and_congr (not_congr (identifiesAt ρ δ s p y))
    (and_congr (not_congr (identifiesAt ρ δ s x y)) (representedAt ρ δ em p x y))))))

theorem apartAt (s : Term N) (r : V) (p q : Term N) :
    sat ρ δ (tellApart s r p q) ↔ Distinguish (givenAt ρ s) (δ r) (givenAt ρ p) (givenAt ρ q) := by
  unfold tellApart Distinguish
  apply (someAt _ _ em _).trans
  apply exists_congr
  intro x
  apply (someAt _ _ em _).trans
  apply exists_congr
  intro y
  let a := place (place ρ x) y
  have u := askAt a δ em (up2 s) (up2 p) (up newVar) newVar
  have v := askAt a δ em (up2 s) (up2 q) (up newVar) newVar
  have k (t : Term N) := weakAt a δ r (up2 t) (up newVar) newVar
  apply (and_congr u (and_congr v
    (not_congr ((agreeAt _ _ _ _).trans (parallel (k p) (k q)))))).trans
  unfold a up2
  repeat rw [shifted]
  exact Iff.rfl

end Space

end ReasonProblem.Diagrams.Reflection
