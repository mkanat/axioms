import ReasonProblem.Diagrams.OneTupleName

/-! Tests for recognizing a tuple name use only the primitive formulas. Each
test on tuples respects agreement, including agreement on all the answers of a
predicate. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {C : Scope} {I J A B : Type}

theorem Fits.symm {x y : Values I J} (e : Fits x y) : Fits y x :=
  ⟨fun i => (e.1 i).symm,fun j => (e.2 j).symm⟩

theorem Codes.definable (s : Block I) (t : Block J)
    {r : C.X → Sign} {x : C.X → Values I J} (f : Letter C r) (k : Components C x) :
    Definable C (fun u => Codes s t (r u) (x u)) := by
  unfold Codes
  apply Definable.and
  · apply s.all
    intro i
    apply Definable.allN
    exact (f.moreN.read ((Named.given _).pair (Named.latest _))).iff
      ((k.1 i).moreN.eq (Named.latest _))
  apply t.all
  intro j
  apply Definable.allN
  exact (f.moreN.read ((Named.given _).pair (Named.latest _))).iff
    ((k.2 j).moreN.read (Named.latest _))

namespace Interpretation
variable (F : Interpretation I J A B) (η : Values A B)
  {x y : C.X → Values I J} {a b c d : Values I J}

theorem domainFormula (k : Components C x) : Definable C (fun u => F.In η (x u)) := by
  apply definableMeans F.domain (fun u => Sum.elim (x u).n η.n)
    (fun u => Sum.elim (x u).p η.p)
  · rintro (i|i)
    · exact k.1 i
    exact .given _
  rintro (i|i)
  · exact k.2 i
  exact .given _

theorem relFormula (m : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B))
    (k : Components C x) (l : Components C y) : Definable C (fun u => Rel m η (x u) (y u)) := by
  apply definableMeans m (fun u => Sum.elim (x u).n (Sum.elim (y u).n η.n))
    (fun u => Sum.elim (x u).p (Sum.elim (y u).p η.p))
  · rintro (i|i|i)
    · exact k.1 i
    · exact l.1 i
    exact .given _
  rintro (i|i|i)
  · exact k.2 i
  · exact l.2 i
  exact .given _

theorem invariant (e : Fits a b) : F.In η a ↔ F.In η b := by
  apply sameMeaning
  · rintro (i|i)
    · exact e.1 i
    exact .self _
  rintro (i|i)
  · exact e.2 i
  exact .self _

theorem relInvariant (m : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B)) (e : Fits a b) (f : Fits c d) :
    Rel m η a c ↔ Rel m η b d := by
  apply sameMeaning
  · rintro (i|i|i)
    · exact e.1 i
    · exact f.1 i
    exact .self _
  rintro (i|i|i)
  · exact e.2 i
  · exact f.2 i
  exact .self _

end Interpretation

end Henkin

end ReasonProblem.Diagrams.Reflection
