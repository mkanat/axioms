import ReasonProblem.Diagrams.FiniteContinuations

/-! Take the relative double negation of having a finite state and a deduction
from its condition. Any two consequences can be used together and every formula
receives a decision under the same double negation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation Space

namespace Task

variable {T : Task} {p q : Line} {a : State}

def Accept (T : Task) (p : Line) :=
  Cover T.result (∃ a, T.At a ∧ Nonempty (Deduction a.2 p))

theorem At.accepts (h : T.At a) (d : Deduction a.2 p) : T.Accept p := .give ⟨a,h,⟨d⟩⟩

namespace Accept

theorem starts (T : Task) : T.Accept (begins T.target) :=
  At.accepts (a := T.firstState) .here .given

theorem pass (h : T.Accept p) (d : Deduction p q) : T.Accept q :=
  Cover.map h fun ⟨a,k,⟨g⟩⟩ => ⟨a,k,⟨.pass g d⟩⟩

theorem pair (h : T.Accept p) (k : T.Accept q) : T.Accept (.and p q) := by
  apply Cover.bind (Cover.pair h k)
  rintro ⟨⟨a,u,⟨m⟩⟩,b,v,⟨n⟩⟩
  rcases u.together v with ⟨d,j,f,g⟩|r
  · obtain ⟨l⟩ := carryProof f
    obtain ⟨t⟩ := carryProof g
    exact j.accepts (.both (.pass l m) (.pass t n))
  exact .done r

theorem conj : T.Accept (.and p q) ↔ T.Accept p ∧ T.Accept q :=
  ⟨fun h => ⟨h.pass (.left .given),h.pass (.right .given)⟩,fun h => h.1.pair h.2⟩

theorem bottom (s : T.Ready) : T.Accept .bot ↔ T.result := by
  refine ⟨fun h => h ?_,Cover.done⟩
  rintro ⟨a,g,⟨d⟩⟩
  obtain ⟨p,k⟩ := s.1.live
  exact g.safe s ⟨_,.one k,⟨.pass (.right .given) d⟩⟩

theorem conflict (s : T.Ready) (h : T.Accept p) (k : T.Accept (no p)) : T.result :=
  (bottom s).mp ((h.pair k).pass (.applyTo (.right .given) (.left .given)))

theorem point (T : Task) (p : Line) :
    Cover T.result (∃ c, T.Accept (yes c p) ∨ T.Accept (denied c p)) := by
  apply (T.pending (code p id)).bind
  rintro ⟨a,u,g⟩
  apply u.more.bind
  rintro ⟨b,h,k⟩
  rcases k.2.decides g with ⟨c,⟨d⟩|⟨d⟩⟩|r
  · obtain ⟨u⟩ := d
    exact .give ⟨c,.inl (h.accepts u)⟩
  · obtain ⟨u⟩ := d
    exact .give ⟨c,.inr (h.accepts u)⟩
  exact .done r

theorem forPositive {c : Line} (h : T.Accept (yes c p)) : T.Accept p :=
  let ⟨d⟩ := positive c p
  h.pass d.right

theorem forNegative {c : Line} (h : T.Accept (denied c p)) : T.Accept (no p) :=
  let ⟨d⟩ := negative c p
  h.pass d.right

theorem complete (T : Task) (p : Line) : Cover T.result (T.Accept p ∨ T.Accept (no p)) :=
  (point T p).map fun ⟨_,g⟩ => g.imp forPositive forNegative

end Accept

end Task

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
