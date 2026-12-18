import ReasonProblem.Diagrams.IterationAndParticipation

/-! A single predicate letter answers every comparison. Its domain is exactly the
legal questions and its two directions are evaluated by one position test. -/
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

def Weak (r : Sign) (p x y : Word) := Entry r p (.pair x y)
def Strict (r : Sign) (p x y : Word) := Weak r p x y ∧ ¬Weak r p y x
def Tells (s : Word) (r : Sign) (p q : Word) :=
  ∃ x y, Ask s p x y ∧ Ask s q x y ∧ ¬(Weak r p x y ↔ Weak r q x y)

variable [Cases]

def ByPosition (f : Sign) (p x y : Word) :=
  ∃ a b c, Fixed f p a ∧ Fixed f x b ∧ Fixed f y c ∧ Pref a b c

def Read (s : Word) (f : Sign) (p x y : Word) := Ask s p x y ∧ ByPosition f p x y

def Reports (s : Word) (f r : Sign) := ∀ p x y, Weak r p x y ↔ Read s f p x y

theorem byPosition (f : Sign) : Triple (ByPosition f) := by
  intro C p x y n l m
  unfold ByPosition
  apply MeasureTest.some
  intro D j a g
  apply MeasureTest.some
  intro E k b t
  apply MeasureTest.some
  intro F i c v
  let e := j.thenGo (k.thenGo i)
  have u := g.shift (k.thenGo i)
  have w := t.shift i
  apply (fixedName f (e.term n) u).and
  apply (fixedName f (e.term l) w).and
  apply (fixedName f (e.term m) v).and
  exact ((w.lt v).imp ((u.plus u).le (w.plus v))).and
    ((v.lt w).imp ((w.plus v).le (u.plus u)))

theorem reports (s : Word) (f : Sign) : ∃ r, Reports s f r :=
  Triple.table (r := Read s f) (fun n l m => (questions s n l m).and (byPosition f n l m))

theorem Reports.asked (h : Reports s f r) (k : Weak r p x y) : Ask s p x y :=
  ((h _ _ _).mp k).1

theorem Reports.answer {a b c : Fraction} (h : Reports s f r)
    (w : Ask s p x y) (l : Fixed f p a) (m : Fixed f x b) (n : Fixed f y c) :
    Weak r p x y ↔ Pref a b c := by
  refine (h _ _ _).trans ⟨?_,fun t => ⟨w,_,_,_,l,m,n,t⟩⟩
  rintro ⟨_,_,_,_,u,v,z,j⟩
  exact changePref j (u.unique l) (v.unique m) (z.unique n)

end Answers
end

/-! The answers respect every identification. Two subjects distinguished by their
answers to the same legal question must have different positions. -/
section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

variable [Cases] (e : Numbering s f) (h : Reports s f r)

include h in
theorem winning {a b c : Fraction} (w : Ask s p x y)
    (l : Fixed f p a) (m : Fixed f x b) (n : Fixed f y c) (k : Wins a b c) :
    Strict r p x y :=
  ⟨(h.answer w l m n).mpr k.pref,fun j => k.excludes ((h.answer w.reverse l n m).mp j)⟩

include e h

theorem total (w : Ask s p x y) : Weak r p x y ∨ Weak r p y x := by
  obtain ⟨a,l⟩ := position e w.1
  obtain ⟨b,m⟩ := position e w.2.1
  obtain ⟨c,n⟩ := position e w.2.2.1
  exact (two a b c).imp (h.answer w l m n).mpr (h.answer w.reverse l n m).mpr

theorem carry (g : Grammar.Same s p q) (a : Grammar.Same s x u) (b : Grammar.Same s y v)
    (k : Weak r p x y) : Weak r q u v := by
  obtain ⟨w,_,_,_,l,m,n,t⟩ := (h _ _ _).mp k
  obtain ⟨_,i⟩ := position e g.formed.2
  obtain ⟨_,j⟩ := position e a.formed.2
  obtain ⟨_,o⟩ := position e b.formed.2
  exact (h.answer (w.change g a b) i j o).mpr
    (changePref t (coincide e g l i) (coincide e a m j) (coincide e b n o))

theorem apartByAnswers {a b : Fraction} (l : Fixed f p a) (m : Fixed f q b)
    (k : Tells s r p q) : ¬Equal a b := by
  obtain ⟨x,y,w,t,g⟩ := k
  obtain ⟨_,u⟩ := position e w.2.1
  obtain ⟨_,v⟩ := position e w.2.2.1
  intro i
  exact g ((h.answer w l u v).trans (Iff.trans
    ⟨fun j => changePref j i (.refl _) (.refl _),fun j => changePref j i.symm (.refl _) (.refl _)⟩
    (h.answer t m u v).symm))

end Answers
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
