import ReasonProblem.Diagrams.ASetBeyondTheRules

/-! Every set of additional starting objects still leaves a particular
family unconstructed. In particular no set contains all the omissions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace System
variable {P : System U}

def enlarge (P : System U) (a : Obj U) : System U :=
  { P with seeds := combine P.seeds a }

variable {a x : Obj U}

theorem Forced.more (b : P.Forced x) (a : Obj U) : (P.enlarge a).Forced x := by
  induction b with
  | start h => exact .start (combineAt.mpr (.inl h))
  | same _ e h => exact .same h e
  | step t _ _ e d i j => exact .step t i j e d

theorem extra (P : System U) (h : x ∈ᵛ a) : (P.enlarge a).Forced x :=
  .start (combineAt.mpr (.inr h))

theorem beyond (P : System U) (a : Obj U) :
    ∃ x, ¬x ∈ᵛ a ∧ ¬P.Forced x ∧ ¬(P.enlarge a).Forced x := by
  obtain ⟨k⟩ := carrier (U := U)
  have h := notForced k (P.enlarge a)
  exact ⟨_,fun u => h (extra P u),fun u => h (u.more a),h⟩

theorem unbounded (P : System U) : ¬∃ a, ∀ x, ¬P.Forced x → x ∈ᵛ a := by
  rintro ⟨a,m⟩
  obtain ⟨x,l,r,_⟩ := P.beyond a
  exact l (m _ r)

theorem noList (d : P.Unique) (a : Obj U) : ¬∀ x, x ∈ᵛ a ∨ P.Generated x := by
  obtain ⟨x,l,r,_⟩ := P.beyond a
  exact fun h => (h x).elim l fun g => r (g.forced d)

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
