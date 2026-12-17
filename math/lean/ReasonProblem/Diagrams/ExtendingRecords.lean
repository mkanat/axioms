import ReasonProblem.Diagrams.RecordingChanges

/-! Every internally finite instruction list can be followed when each valid
state has a valid response. Only the predecessor of the list needs to be
recorded. At this point there is no determinism assumption. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

namespace Policy

variable {P : Policy} {d r i j : Sign} {a b x y : Word}

theorem start (em : ClassicalCases) (v : P.valid P.initial) : P.Reached alphabet.blank P.initial := by
  obtain ⟨d,h⟩ := Henkin.singleton em alphabet.blank
  obtain ⟨r,k⟩ := constantRows em P.initial
  refine ⟨d,r,⟨fun t _ => ⟨_,k t,v⟩,fun _ => k _,?_⟩,(h _).mpr (.self _),k _⟩
  exact fun a x m => (Eqv.separate a x ((h _).mp m)).elim

theorem Reached.valid (h : P.Reached x i) : P.valid i := by
  obtain ⟨_,_,g,k,s⟩ := h
  obtain ⟨_,l,m⟩ := g.1 _ k
  exact P.same (l.same s) m

theorem Reached.moves (h : P.Reached x i) (e : Eqv x y) : P.Reached y i :=
  let ⟨_,_,g,k,s⟩ := h
  ⟨_,_,g,(e.respects _).mp k,s.respects e⟩

theorem Reached.preceded (h : P.Reached (.pair a x) j) :
    ∃ i, P.Reached x i ∧ P.step a i j := by
  obtain ⟨_,_,g,m,s⟩ := h
  obtain ⟨k,i,b,u,v,t⟩ := g.2.2 _ _ m
  exact ⟨i,⟨_,_,g,k,u⟩,P.transport (.self _) (.self _) (v.same s) t⟩

theorem append (em : ClassicalCases) (g : P.Good d r) (k : Has d x)
    (l : Slice r x i) (v : P.valid j) (t : P.step a i j)
    (fresh : ¬Has d (.pair a x)) : P.Reached (.pair a x) j := by
  obtain ⟨e,w,m,u,s⟩ := insert em d r j (.pair a x) fresh
  refine ⟨e,w,⟨?_,?_,?_⟩,(m _).mpr (.inr (.self _)),u⟩
  · intro z f
    rcases (m z).mp f with p|p
    · obtain ⟨q,o,n⟩ := g.1 _ p
      exact ⟨q,(s _ p).moves o,n⟩
    exact ⟨j,u.respects p.symm,v⟩
  · intro z
    have p := ((m _).mp z).resolve_right (fun l => Eqv.separate _ _ l.symm)
    exact (s _ p).moves (g.2.1 p)
  intro b y f
  rcases (m _).mp f with p|p
  · obtain ⟨q,i',j',l',u',t'⟩ := g.2.2 _ _ p
    exact ⟨(m _).mpr (.inl q),i',j',(s _ q).moves l',(s _ p).moves u',t'⟩
  have h := p.parts
  exact ⟨(m _).mpr (.inl ((h.2.respects d).mpr k)),i,j,
    ((s _ k).moves l).respects h.2.symm,u.respects p.symm,
    P.transport h.1.symm (.self _) (.self _) t⟩

theorem covers (em : ClassicalCases) (h : P.CanContinue) : ∀ x, P.Covers x := by
  apply (P.coversDef em).induction em ⟨_,start em h.1⟩
  rintro a x _ ⟨i,d,r,g,k,l⟩
  rcases em (Has d (.pair a x)) with m|m
  · obtain ⟨j,t,_⟩ := g.1 _ m
    exact ⟨j,d,r,g,m,t⟩
  have z : P.Reached x i := ⟨d,r,g,k,l⟩
  obtain ⟨j,v,t⟩ := h.2 a i z.valid
  exact ⟨j,append em g k l v t m⟩

end Policy

end Change

end ReasonProblem.Diagrams.Reflection
