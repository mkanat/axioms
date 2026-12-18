import ReasonProblem.Diagrams.PreservingOldQuestions

/-! Use only triple codes that are questions in some stock. For any particular stock
the filter by its legal questions recovers the very same lawful preferences as
before. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

def Selects (s : Word) (g r : Sign) :=
  ∀ p x y, Weak r p x y ↔ Ask s p x y ∧ Weak g p x y

abbrev Lawful (s : Word) (r : Sign) :=
  Reading.AtInput s r (Space.laws Space.newVar none)

def Serves (g : Sign) :=
  ∀ s, ∃ r, Lawful s r ∧ Selects s g r

variable [Cases]

theorem drawn (f : Sign) (e : ∀ s, Numbering s f) :
    ∃ g, Serves g ∧ ∀ p x y, Weak g p x y ↔ ∃ s, Read s f p x y := by
  let a := fun p x y => ∃ s, Read s f p x y
  have q : Triple a := by
    intro C p x y i j k
    unfold a Read
    apply Definable.someN Cases.em
    exact (inputs (.latest _) i.moreN j.moreN k.moreN).and (byPosition f i.moreN j.moreN k.moreN)
  obtain ⟨g,w⟩ := q.table
  refine ⟨g,?_,w⟩
  intro s
  obtain ⟨r,k⟩ := reports s f
  refine ⟨r,Reading.laws (e s) k,fun p x y => (k _ _ _).trans
    ⟨fun t => ⟨t.1,(w _ _ _).mpr ⟨s,t⟩⟩,?_⟩⟩
  rintro ⟨l,m⟩
  obtain ⟨_,_,u⟩ := (w _ _ _).mp m
  exact ⟨l,u⟩

theorem shared : ∃ g, Serves g :=
  let ⟨_,v⟩ := Index.uniform
  let ⟨_,w,_⟩ := drawn _ v
  ⟨_,w⟩

end Answers
end

/-! The common table is used as a rule for selecting answers. Restricting to
questions available at the current stock gives a lawful row. -/
section
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

def slice (s : Pattern N) (g r : V) : Sentence N V :=
  three s fun t p x y => agree (weak r p x y) (.and (ask t p x y) (weak g p x y))

def fromHere {X : Type} : Option Empty → Option X := Option.map Empty.elim

def firstLaw : Sentence (Option Empty) (Option Empty) := Space.laws newVar none

def works (g : V) : Sentence N V := .allN (someP
  (.and (reletter fromHere fromHere firstLaw) (slice newVar (some g) none)))

def common : Sentence Empty Empty := someP (works none)

theorem sliceAt [Cases] (s : Pattern N) (g r : V) :
    Means (slice s g r) ρ δ ↔ Selects (replace ρ s) (δ g) (δ r) := by
  apply forall_congr'
  intro p
  apply forall_congr'
  intro x
  apply forall_congr'
  intro y
  let σ := place (place (place ρ p) x) y
  have t : replace σ (up3 s) = replace ρ s :=
    (upAt _ _ _).trans ((upAt _ _ _).trans (upAt _ _ _))
  apply (agreeAt σ δ _ _).trans
  apply transferIff Iff.rfl
  apply and_congr _ Iff.rfl
  apply (asked σ δ _ _ _ _).trans
  rw [t]
  exact Iff.rfl

theorem worksAt [Cases] (g : V) :
    Means (works g) ρ δ ↔ Serves (δ g) := by
  unfold works Serves
  apply forall_congr'
  intro s
  apply (existsRow _ _ Cases.em _).trans
  apply exists_congr
  intro r
  apply and_congr _ (sliceAt _ _ _ _ _)
  have l : ∀ i : Option Empty, place ρ s (Option.map (Empty.elim : Empty → N) i) =
      place Empty.elim s i := by
    rintro (_|i)
    · rfl
    exact i.elim
  have k : ∀ j : Option Empty, place δ r (Option.map (Empty.elim : Empty → V) j) =
      place Empty.elim r j := by
    rintro (_|i)
    · rfl
    exact i.elim
  exact relettered firstLaw fromHere fromHere l k

end Reading
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
