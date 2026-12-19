import ReasonProblem.Translation.Delivery
import ReasonProblem.Approximation.Gap
import ReasonProblem.Approximation.Independent

/-! Use the *same* controller for the list of names. Separately,
there is a valid rule for which no proof inscription can pass either
checker for the specified validity sentence or its negation. -/
namespace ReasonProblem.Implementation
open ReasonSpace Paper Current Selection Inscription Measure
variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {m : Device}

def Presents (m : Device) (s : Laws I) (a b c : I) (j : Count) (x : Name) :=
  ∀ i, let arg := Simulate.searchFor Measure.Index.list (key j i)
    (∃ d, m.Stops s a b c arg d) ∧
    ∀ d, m.Stops s a b c arg d → ∃ y, Measure.Index.unpack y = x.reply i ∧
      ∀ z, Stack.Reads s a b c (d .third) z ↔ z = y

theorem realises (h : m.Accurate) (r : Start.Ready s a b c) {j : Count} {x : Name}
    (u : Measure.Index.Identifies j x) : Presents m s a b c j x := by
  intro i
  obtain ⟨yes,safe⟩ := Device.finds h s r.first r.second r.third Measure.Index.list (key j i)
  refine ⟨yes.mpr ⟨_,(u i _).mpr rfl⟩,fun d e => ?_⟩
  obtain ⟨y,f,g⟩ := safe d e
  exact ⟨_,(congrArg Measure.Index.unpack ((u i y).mp f)).trans (Measure.Index.recovered _),g⟩

theorem whole_list (h : m.Accurate) (r : Start.Ready s a b c) :
    (∀ j, ∃ x, Presents m s a b c j x) ∧ (∀ x, ∃ j, Presents m s a b c j x) := by
  constructor
  · intro j
    obtain ⟨x,u⟩ := Measure.Index.total j
    exact ⟨_,realises h r u⟩
  intro x
  obtain ⟨j,u⟩ := Measure.Index.every_name x
  exact ⟨_,realises h r u⟩

open Script Written Certification.Gap

def NoProof (s : Laws I) (a b c : I) {k : Kind} (p : Claim Closed Empty k) :=
  (¬∃ u, OnBoth a b u ∧ Reports s a b c (weights (goal p a b)) u true) ∧
  (¬∃ u, OnBoth a b u ∧ SourceReply s p a b c u true)

theorem independent (r : Start.Ready s a b c) :
    NoProof s a b c (valid exampleProgram) ∧
      NoProof s a b c (Claim.deny (valid exampleProgram)) :=
  ⟨⟨fun h => no_direct.1 ((r.check _).mp h),
    fun h => unprovable ((r.classicalCheck _).mp h)⟩,
   ⟨fun h => no_direct.2 ((r.check _).mp h),
    fun h => no_counterproof ((r.classicalCheck _).mp h)⟩⟩

end ReasonProblem.Implementation

namespace ReasonProblem.Implementation
open ReasonSpace Paper Current Selection Inscription Measure Script Written Certification.Gap

def Analyses (m : Device) {I : Type} [Fintype I] (s : Laws I) (a b c : I) :=
  Start.Ready s a b c ∧
    (∀ j, ∃ x, Presents m s a b c j x) ∧ (∀ x, ∃ j, Presents m s a b c j x) ∧
    NoProof s a b c (valid exampleProgram) ∧ NoProof s a b c (Claim.deny (valid exampleProgram))

theorem all_inputs : ∃ m : Device, m.Accurate ∧ ∀ {I : Type} [Fintype I] (s : Laws I),
    ∃ (t : Laws (Option I)) (u : Laws (Option (Option I))) (v : Laws (Option (Option (Option I)))),
    Extends s t ∧ Extends t u ∧ Extends u v ∧ Analyses m v (some (some none)) (some none) none := by
  obtain ⟨m,h⟩ := single
  refine ⟨m,h,?_⟩
  intro I inst s
  obtain ⟨t,u,v,x,y,z,r⟩ := Start.from_any s
  exact ⟨t,u,v,x,y,z,r,(whole_list h r).1,(whole_list h r).2,independent r⟩

end ReasonProblem.Implementation
