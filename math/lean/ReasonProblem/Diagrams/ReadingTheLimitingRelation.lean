import ReasonProblem.Diagrams.SettledAnswersAndAcceptance

/-! Use double negation of a settled yes as the equality and
membership tests. The exact condition for their relative truth is the
consistency of the checker. This statement takes no cases on proof existence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

variable {V : Type}

def eventual (p : Line) := ¬¬(question p).Settles true

def limit : Henkin.Candidate where
  D := Sign
  eq i j := eventual (.equal i j)
  mem i j := eventual (.member i j)

theorem sameTruth (g : Consistent) (p : Formula V) (f : V → Sign) :
    Truth False singleModel p f ↔ Truth False limit p f := by
  induction p with
  | equal | member => exact coverCongr (yesLimit g _)
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l f) (r f)
  | or _ _ l r => exact coverCongr (or_congr (l f) (r f))
  | imp _ _ l r => exact imp_congr (l f) (r f)
  | all _ k => exact forall_congr' fun _ => k _
  | ex _ k => exact coverCongr (exists_congr fun _ => k _)

theorem sameQuestion (g : Consistent) (p : Formula V) (f : V → Sign) :
    eventual (rename p f) ↔ Truth False limit p f :=
  (yesLimit g _).symm.trans
    ((Task.reading (ready (safe.mp g)) p f).trans (sameTruth g p f))

theorem sameEquality (g : Consistent) : Deduction.Equality limit := by
  have e (i j : Sign) : singleModel.eq i j ↔ limit.eq i j := yesLimit g _
  have m (i j : Sign) : singleModel.mem i j ↔ limit.mem i j := yesLimit g _
  constructor
  · exact fun i => (e i i).mp (equality.refl i)
  · exact fun h => (e _ _).mp (equality.symm ((e _ _).mpr h))
  · exact fun h k => (e _ _).mp (equality.trans ((e _ _).mpr h) ((e _ _).mpr k))
  intro i j h k
  obtain ⟨l,r⟩ := equality.subst i j ((e _ _).mpr h) k
  exact ⟨(m _ _).symm.trans (l.trans (m _ _)),(m _ _).symm.trans (r.trans (m _ _))⟩

theorem exactRelative :
    Consistent ↔ Deduction.Equality limit ∧ Relative False limit :=
  ⟨fun g => ⟨sameEquality g,fun p t =>
    (sameTruth g _ Empty.elim).mp (oneReading.mp g p t)⟩,
    fun h => possible.mpr ⟨limit,h⟩⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
