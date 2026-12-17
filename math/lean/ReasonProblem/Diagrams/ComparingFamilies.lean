import ReasonProblem.Diagrams.AdaptiveReplies

/-! Tests on finite observations see exactly the same overlaps as tests for
agreement on a given finite list. Tests for agreement on all inputs recover
membership in every extensional family. A particular pair of families separates
the two methods. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

abbrev Family := Rule → Prop

def Respects (F : Family) := ∀ r t, r.Same t → F r → F t
def Meets (F G : Family) := ∃ r, F r ∧ G r
def Together (F G : Family) := ∀ r, F r ↔ G r
def Sample (r : Rule) (s : Sign) : Family := fun t => r.Matches t s
def One (r : Rule) : Family := fun t => r.Same t
def All : Family := fun _ => True
def AtLeastOne : Family := fun r => ∃ x, r.Yes x

variable {F G H : Family}

theorem sampleLocal (r : Rule) (s : Sign) : Local (Sample r s) :=
  fun _ k => ⟨s,fun _ h => Rule.Matches.link k h⟩

theorem bySample (h : ∀ r s, Meets F (Sample r s) → Meets G (Sample r s))
    (m : Local H) : Meets F H → Meets G H := by
  rintro ⟨r,f,g⟩
  obtain ⟨s,k⟩ := m r g
  obtain ⟨t,u,v⟩ := h r s ⟨r,f,fun _ _ => Iff.rfl⟩
  exact ⟨t,u,k _ v⟩

theorem finiteProbes (F G : Family) :
    (∀ H, Local H → (Meets F H ↔ Meets G H)) ↔
    (∀ r s, Meets F (Sample r s) ↔ Meets G (Sample r s)) :=
  ⟨fun h r s => h _ (sampleLocal r s),fun h _ m =>
    ⟨bySample (fun _ _ => (h _ _).mp) m,bySample (fun _ _ => (h _ _).mpr) m⟩⟩

theorem atOne (h : Respects F) (r : Rule) : Meets F (One r) ↔ F r :=
  ⟨fun ⟨_,u,k⟩ => h _ _ (Rule.Same.flip k) u,fun k => ⟨r,k,r.self⟩⟩

theorem singletonProbes (f : Respects F) (g : Respects G) :
    (∀ r, Meets F (One r) ↔ Meets G (One r)) ↔ Together F G :=
  ⟨fun h r => (atOne f r).symm.trans ((h _).trans (atOne g r)),
    fun h r => (atOne f r).trans ((h r).trans (atOne g r).symm)⟩

theorem allRespects : Respects All := fun _ _ _ => id
theorem someRespects : Respects AtLeastOne :=
  fun _ _ h ⟨x,k⟩ => ⟨x,(h x).mp k⟩

theorem indistinguishable (h : Local H) : Meets All H ↔ Meets AtLeastOne H := by
  refine ⟨?_,fun ⟨r,_,k⟩ => ⟨r,trivial,k⟩⟩
  rintro ⟨r,_,k⟩
  obtain ⟨x,a,_,u,_,d,_⟩ := openAnswers h k
  exact ⟨a,⟨x,d⟩,u⟩

theorem adaptive (P : Plan) (i : Sign) (b : Bool) :
    Meets All (fun r => Stops P r i b) ↔ Meets AtLeastOne (fun r => Stops P r i b) :=
  indistinguishable (observed P i b)

theorem separates : Meets All (One Rule.never) ∧ ¬Meets AtLeastOne (One Rule.never) :=
  ⟨(atOne allRespects _).mpr trivial,fun k =>
    let ⟨x,g⟩ := (atOne someRespects _).mp k
    Rule.absent x g⟩

end Patterns

end ReasonProblem.Diagrams.Reflection
