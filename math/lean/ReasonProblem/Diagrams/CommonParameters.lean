import ReasonProblem.Diagrams.SubstitutionSentence

/-! A condition for parameters may itself be any formula. The proofs establish
its satisfiability and each translation under that same condition. The tests
need no metatheoretic uniformity of the supplied proofs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Interpretation
variable {I J A B N V X : Type} (F : Interpretation I J A B)

open SetProof

variable (a : Block A) (b : Block B) (r : Sentence A B)

def givenParameters : Sentence (A ⊕ Empty) (B ⊕ Empty) :=
  reletter Sum.inl Sum.inl r

def supplied : Sentence Empty Empty := someTuple a b (givenParameters r)

def required (p : Formula Empty) : Sentence Empty Empty :=
  over a b (.imp (givenParameters r) (F.assertion p))

theorem givenAt (η : Values A B) :
    Means (givenParameters r) (Sum.elim η.n Empty.elim) (Sum.elim η.p Empty.elim) ↔
      Means r η.n η.p :=
  relettered r _ _ (fun _ => rfl) (fun _ => rfl)

theorem obtainParameters (em : Space.ClassicalCases) (u : Certified (supplied a b r)) :
    ∃ η : Values A B, Means r η.n η.p := by
  obtain ⟨η,h⟩ := (forSomeTuple em a b (givenParameters r) _ _).mp (sound em u)
  exact ⟨η,(givenAt r η).mp h⟩

theorem testWith (em : Space.ClassicalCases) {η : Values A B} (g : Means r η.n η.p)
    (p : Formula Empty) (k : Certified (F.required a b r p)) : (F.candidate η).Tests p := by
  have f := (forAllTuples a b (.imp (givenParameters r) (F.assertion p)) _ _).mp (sound em k)
  exact (F.assertionAt em η p).mp (f η ((givenAt r η).mpr g))

theorem noCommon (em : Space.ClassicalCases) (u : Certified (supplied a b r))
    (s : Certified (F.required a b r substitution))
    (t : ∀ p, Tested p → Certified (F.required a b r p)) : False := by
  obtain ⟨η,g⟩ := obtainParameters a b r em u
  have k := fun p h => F.testWith a b r em (η := η) g p (t p h)
  exact Candidate.Names.excluded em (F.candidate η) (F.names η em (k _ .ext))
    ((substitutionAt _).mp (F.testWith a b r em (η := η) g _ s)) k

theorem noCommonZFC (em : Space.ClassicalCases) (u : Certified (supplied a b r))
    (s : Certified (F.required a b r substitution))
    (t : ∀ p, ZFC p → Certified (F.required a b r p)) : False :=
  F.noCommon a b r em u s (fun p h => t p (.tested h))

end Interpretation

end Henkin

end ReasonProblem.Diagrams.Reflection
