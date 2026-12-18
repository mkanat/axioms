import ReasonProblem.Diagrams.InternalAnswerRows

/-! Prove transitivity, joint preference with its strict clause, and both balance
implications in the same row. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

variable [Cases] (e : Numbering s f) (h : Reports s f r)

include e h

omit e in
theorem transitive (a : Weak r p x y) (b : Weak r p y z) (w : Ask s p x z) :
    Weak r p x z := by
  obtain ⟨_,_,_,_,l,m,n,t⟩ := (h _ _ _).mp a
  obtain ⟨_,_,_,_,u,v,k,g⟩ := (h _ _ _).mp b
  exact (h.answer w l m k).mpr
    (Fraction.transitive t (changePref g (u.unique l) (v.unique n) (.refl _)))

omit e in
theorem agreement (a : Weak r p x y) (b : Weak r q x y) (w : Ask s (bracket p q) x y) :
    Weak r (bracket p q) x y ∧ (¬Weak r p y x → ¬Weak r (bracket p q) y x) := by
  obtain ⟨j,_,_,_,l,m,n,t⟩ := (h _ _ _).mp a
  obtain ⟨g,_,_,_,u,_,_,_⟩ := (h _ _ _).mp b
  have k := (h.answer g u m n).mp b
  refine ⟨(h.answer w (l.joint u) m n).mpr (combinePref t k),fun v => ?_⟩
  have d := wins (fun y => v ((h.answer j.reverse l n m).mpr y))
  exact (winning h w (l.joint u) m n (d.both k)).2

theorem balance (x y : Word) :
    (Ask s (bracket x y) x y → Weak r (bracket x y) x y) ∧
    (Ask s x (bracket x y) y → Tells s r x y → ¬Weak r x y (bracket x y)) := by
  constructor
  · intro w
    obtain ⟨_,l⟩ := position e w.2.1
    obtain ⟨_,m⟩ := position e w.2.2.1
    exact (h.answer w (l.joint m) l m).mpr (center _ _)
  intro w t
  obtain ⟨_,l⟩ := position e w.1
  obtain ⟨_,m⟩ := position e w.2.2.1
  exact (winning h w l (l.joint m) m (closer (apartByAnswers e h l m t))).2

end Answers
end

/-! The approach argument supplies a grammatical iteration for stability. With three
distinct individuals it supplies two legal questions with opposite strict answers.
-/
section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

variable [Cases] (e : Numbering s f) (h : Reports s f r)

include e h

theorem stable (t : Strict r p x y) :
    ∃ z, Later p y z ∧ Ask s p x z ∧ Strict r p x z := by
  obtain ⟨w,_,_,_,l,m,n,_⟩ := (h _ _ _).mp t.1
  have k := wins (fun v => t.2 ((h.answer w.reverse l n m).mpr v))
  obtain ⟨_,g,a⟩ := k.last
  obtain ⟨z,_,⟨d,b,c⟩,u,v⟩ := close w.1 w.2.2.1 l n g
  have q := a _ v
  obtain ⟨i,j,k,x',y',z',r'⟩ := w.2.2.2.2.2.2
  have ask : Ask s p x z :=
    ⟨w.1,w.2.1,b,w.2.2.2.1,apart e l u q.apart,apart e m u q.different,
      i,j,k,x',y',c _ (.inr z'),r'⟩
  exact ⟨_,d,ask,winning h ask l m u q⟩

theorem separate (a : Listed s i) (b : Listed s j) (c : Listed s k) (d : Different i j k) :
    Tells s r (point i) (point j) := by
  obtain ⟨_,l⟩ := locate e a
  obtain ⟨_,m⟩ := locate e b
  obtain ⟨_,n⟩ := locate e c
  obtain ⟨_,g,t⟩ := opposite (fun v => d.1 (injects e a b l m v))
  have u := Form.single a
  have v := Form.single b
  obtain ⟨z,_,⟨_,p,o⟩,q,w⟩ := close (.single c) u n l g
  obtain ⟨left,right⟩ := t _ w
  have y := l.joint m
  have pk := o k (.inl (.one k))
  have mi := (Uses.one i).left (point j)
  have mj := (Uses.one j).right (point i)
  have first : Ask s (point i) z (bracket (point i) (point j)) :=
    ⟨u,p,u.joint v,fun h => d.2.1 (atPoint ((h.preserves _).mpr pk)),
      fun h => d.1 (atPoint ((h.preserves _).mpr mj)),apart e q y left.different,
      i,k,j,.one _,pk,mj,d.2.1,d.1,fun h => d.2.2 h.symm⟩
  have second : Ask s (point j) (bracket (point i) (point j)) z :=
    ⟨v,u.joint v,p,fun h => d.1 (atPoint ((h.preserves _).mpr mi)).symm,
      fun h => d.2.2 (atPoint ((h.preserves _).mpr pk)),apart e y q right.different,
      j,i,k,.one _,mi,pk,fun h => d.1 h.symm,d.2.2,d.2.1⟩
  exact ⟨_,_,first,second.reverse,fun g =>
    (winning h second m y q right).2 (g.mp (winning h first l q y left).1)⟩

end Answers
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
