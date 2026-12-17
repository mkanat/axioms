import ReasonProblem.Diagrams.DecisionsTogether

/-! Acceptance respects the logical operations. The hard direction for a
universal quantifier is guaranteed by the counterexample placed at its own
stage. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof Raw
abbrev putN (p : Sentence (Option Sign) Sign) (x : Word) := subF (plug x) id p
abbrev putP (q : Sentence Sign (Option Sign)) (i : Sign) := applyP q i

theorem variableAt (p : Sentence (Option Sign) Sign) (x : Sign) :
    applyN p x = putN p (.var x) :=
  subF_eq (fun i => by cases i <;> rfl) (fun _ => rfl) p

variable (em : Space.ClassicalCases)
namespace Accept

theorem conjunction {p q : Line} : Accept (.and p q) ↔ Accept p ∧ Accept q :=
  ⟨fun g => ⟨g.pass (Consequence.self _).left,g.pass (Consequence.self _).right⟩,
    fun h => h.1.pair h.2⟩

theorem atRight {n : Count} {c p : Line} (a : At n (.and c p)) : Accept p :=
  ⟨n,.and c p,a,(Consequence.self _).right⟩

include em

theorem implication {p q : Line} : Accept (.imp p q) ↔ (Accept p → Accept q) := by
  refine ⟨fun h => h.mp,fun f => ?_⟩
  rcases complete em p with k|k
  · exact (f k).pass ((Consequence.self q).extra p).discharge
  exact k.pass (Consequence.discharge (fun _ _ =>
    ((Given.self _).left.mp (Given.self _).right).absurd _))

theorem denied {p : Line} : Accept (neg p) ↔ ¬Accept p :=
  ⟨fun h k => k.contra h,fun f => (complete em _).resolve_left f⟩

theorem point (p : Line) : Accept p ∨ ∃ c, Accept (refusal c p) := by
  obtain ⟨c,d,_,a,t⟩ := fullStep em p
  rcases t with ⟨_,rfl⟩|⟨_,rfl⟩
  · exact .inl (atRight a)
  exact .inr ⟨c,_,_,a,.self _⟩

theorem witnessN (p : Sentence (Option Sign) Sign) (h : ¬Accept (.allN p)) :
    ∃ x, Accept (neg (putN p (.var x))) := by
  obtain ⟨c,a⟩ := (point em (.allN p)).resolve_left h
  refine ⟨reserve (.and c (neg (.allN p))) (.allN p),?_⟩
  rw [← variableAt]
  exact conjunction.mp a |>.2

theorem witnessP (p : Sentence Sign (Option Sign)) (h : ¬Accept (.allP p)) :
    ∃ x, Accept (neg (putP p x)) := by
  obtain ⟨c,a⟩ := (point em (.allP p)).resolve_left h
  exact ⟨reserve (.and c (neg (.allP p))) (.allP p),(conjunction.mp a).2⟩

theorem allSigns {p : Sentence (Option Sign) Sign} :
    Accept (.allN p) ↔ ∀ x, Accept (putN p x) := by
  constructor
  · exact fun h x => h.pass (fun n v =>
      ProofOf.binders.2.2.1 _ _ _ (expand (substituteFormula (supplyN n x)
        (f := id) (w := v) (v := v) (z := keep) (fun i => Check.sameP _) p)))
  intro f
  rcases em (Accept (.allN p)) with h|h
  · exact h
  obtain ⟨x,t⟩ := witnessN em p h
  exact ((f (.var x)).contra t).elim

theorem allPredicates {p : Sentence Sign (Option Sign)} :
    Accept (.allP p) ↔ ∀ i, Accept (putP p i) := by
  constructor
  · exact fun h i => h.pass (fun n v =>
      ProofOf.binders.2.2.2.1 _ _ _ (expand (substituteFormula (s := keep)
        (σ := atom) (n := n) (m := n) (fun _ => Check.sameN _) (supplyP v i) p)))
  intro f
  rcases em (Accept (.allP p)) with h|h
  · exact h
  obtain ⟨i,t⟩ := witnessP em p h
  exact ((f i).contra t).elim

end Accept

end Henkin

end ReasonProblem.Diagrams.Reflection
