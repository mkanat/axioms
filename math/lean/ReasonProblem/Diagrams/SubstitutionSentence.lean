import ReasonProblem.Diagrams.TupleIncidence

/-! Two requirements on a proposed translation. Equality allows substitution in
membership in either position, and all assertions have to be conclusions of
finite derivations. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof SetLanguage
def substitution : Formula Empty :=
  .all (.all (.imp (.equal (some none) none)
    (.all (.and
      (equiv (.member (some (some none)) none) (.member (some none) none))
      (equiv (.member none (some (some none))) (.member none (some none)))))))

theorem substitutionAt (B : Candidate) : B.Tests substitution ↔ B.Substitution := by
  constructor
  · intro k a b h c
    have q := k a b h c
    exact ⟨⟨q.1.1,q.1.2⟩,⟨q.2.1,q.2.2⟩⟩
  intro k a b h c
  have q := k a b h c
  exact ⟨⟨q.1.mp,q.1.mpr⟩,⟨q.2.mp,q.2.mpr⟩⟩

def Certified (p : Sentence Empty Empty) :=
  ProofOf (p.write Empty.elim Empty.elim)

namespace Interpretation
open SetProof

variable {I J A B : Type} (F : Interpretation I J A B)

def assertion (p : Formula Empty) : Sentence (A ⊕ Empty) (B ⊕ Empty) :=
  F.translate p frontTuple Empty.elim

theorem assertionAt (em : Space.ClassicalCases) (η : Values A B) (p : Formula Empty) :
    Means (F.assertion p) (Sum.elim η.n Empty.elim) (Sum.elim η.p Empty.elim) ↔
      (F.candidate η).Tests p :=
  translated (F := F) (τ := Empty.elim) em p (readsFront η Empty.elim Empty.elim)
    (fun i => i.elim)

def fixed (G : Interpretation I J Empty Empty) (p : Formula Empty) : Sentence Empty Empty :=
  G.translate p ⟨Empty.elim,Empty.elim⟩ Empty.elim

theorem fixedTest (em : Space.ClassicalCases) (G : Interpretation I J Empty Empty)
    (p : Formula Empty) (h : Certified (G.fixed p)) :
    (G.candidate ⟨Empty.elim,Empty.elim⟩).Tests p := by
  apply (translated (F := G) (η := ⟨Empty.elim,Empty.elim⟩)
    (θ := ⟨Empty.elim,Empty.elim⟩) (ρ := Empty.elim) (δ := Empty.elim)
    (e := Empty.elim) (τ := Empty.elim) em p ⟨fun i => i.elim,fun i => i.elim⟩
    (fun i => i.elim)).mp
  exact sound em h

theorem noFixed (em : Space.ClassicalCases) (G : Interpretation I J Empty Empty)
    (s : Certified (G.fixed substitution)) (t : ∀ p, Tested p → Certified (G.fixed p)) :
    False :=
  Candidate.Names.excluded em _ (G.names _ em (G.fixedTest em _ (t _ .ext)))
    ((substitutionAt _).mp (G.fixedTest em _ s)) (fun p k => G.fixedTest em p (t p k))

theorem noFixedZFC (em : Space.ClassicalCases) (G : Interpretation I J Empty Empty)
    (s : Certified (G.fixed substitution)) (t : ∀ p, ZFC p → Certified (G.fixed p)) : False :=
  G.noFixed em s (fun p k => t p (.tested k))

end Interpretation

end Henkin

end ReasonProblem.Diagrams.Reflection
