import ReasonProblem.Diagrams.ConsequencesAtStates

/-! Implication and the universal quantifier have their ordinary clauses. The
disjunction and existential clauses use a relative double negation around the
alternatives or witnesses. The Boolean cases cited in deductions remain
explicit. -/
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

namespace Accept
variable {T : Task} {p q : Line} {t : Body}

theorem implies : T.Accept (.imp p q) ↔ (T.Accept p → T.Accept q) := by
  constructor
  · exact fun h k => (h.pair k).pass (.applyTo (.left .given) (.right .given))
  intro h
  apply Cover.bind (complete T p)
  rintro (g|g)
  · exact (h g).pass (.assumeThat (.left .given))
  exact g.pass (.assumeThat (.absurd (.applyTo (.left .given) (.right .given))))

theorem alternatives : T.Accept (.or p q) ↔ Cover T.result (T.Accept p ∨ T.Accept q) := by
  constructor
  · intro h
    apply (complete T p).map
    rintro (u|u)
    · exact .inl u
    exact .inr ((h.pair u).pass (.casesOf (.left .given)
      (.absurd (.applyTo (.right (.left .given)) (.right .given))) (.right .given)))
  intro h
  apply h.bind
  rintro (g|g)
  · exact g.pass (.introL .given)
  exact g.pass (.introR .given)

theorem every (s : T.Ready) : T.Accept (.all t) ↔ ∀ i, T.Accept (plug t i) := by
  constructor
  · exact fun h i => h.pass (.specialize i .given)
  intro h
  apply (point T (.all t)).bind
  rintro ⟨c,v|v⟩
  · exact forPositive v
  have n : T.Accept (no (plug t (fresh (.and c (no (.all t))) t))) :=
    v.pass (.right .given)
  exact .done (conflict s (h _) n)

theorem witness (s : T.Ready) :
    T.Accept (.ex t) ↔ Cover T.result (∃ i, T.Accept (plug t i)) := by
  constructor
  · intro h
    apply (point T (.ex t)).bind
    rintro ⟨c,u|u⟩
    · exact .give ⟨fresh (.and c (.ex t)) t,u.pass (.right .given)⟩
    exact .done (conflict s h (forNegative u))
  intro h
  apply h.bind
  rintro ⟨i,g⟩
  exact g.pass (.exhibit i .given)

theorem includes (s : T.Ready) {a : Statement} (h : T.premises a) :
    T.Accept (liftClosed a) := by
  apply (complete T (liftClosed a)).bind
  rintro (m|n)
  · exact m
  apply Cover.done
  apply n
  rintro ⟨d,t,⟨k⟩⟩
  exact t.safe s ⟨a,.one h,⟨.applyTo (.pass (.right .given) k) (.left .given)⟩⟩

theorem fails (s : T.Ready) (k : T.Accept (liftClosed T.target)) : T.result :=
  conflict s k (starts _)

end Accept

end Task

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
