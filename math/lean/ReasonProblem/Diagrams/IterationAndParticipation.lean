import ReasonProblem.Diagrams.InvarianceOfInternalPositions

/-! For a fixed subject and target the positions attained by valid iterations form
an expressible family. Keep both sets of contributors as witnesses throughout the
iteration. -/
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
open Grammar Labels Fraction
namespace Positions

variable [Cases] {s i j x y z : Word} {f r : Sign} {a b c d : Fraction}

def Stage (s x y t : Word) :=
  Later x y t ∧ Form s t ∧ ∀ i, Uses x i ∨ Uses y i → Uses t i

def Reached (f : Sign) (s x y : Word) (a : Fraction) :=
  ∃ t, Stage s x y t ∧ Fixed f t a

theorem stages (s x y : Word) : Test (Stage s x y) := by
  intro C t n
  unfold Stage
  apply (laterName (.given x) (.given y) n).and
  apply (formName (.given s) n).and
  apply Definable.allN
  have w := Named.latest C
  exact ((usesName (.given x) w).or Cases.em (usesName (.given y) w)).imp (usesName n.moreN w)

theorem reached (f : Sign) (s x y : Word) : Fraction.Test (Reached f s x y) := by
  intro C a m
  unfold Reached
  apply Definable.someN Cases.em
  exact (stages s x y (.latest _)).and (fixedName f (.latest _) m.moreN)

theorem first (u : Form s x) (v : Form s y) (l : Fixed f x a) (r : Fixed f y b) :
    Reached f s x y (mid a b) :=
  ⟨_,⟨rules.2.2.2.2.2.1 _ _,u.joint v,fun _ => atJoint.mpr⟩,l.joint r⟩

theorem next (v : Form s y) (r : Fixed f y b) (h : Reached f s x y a) :
    Reached f s x y (mid a b) :=
  let ⟨_,⟨g,p,k⟩,t⟩ := h
  ⟨_,⟨rules.2.2.2.2.2.2 _ _ _ g,p.joint v,fun i h => (k i h).left _⟩,t.joint r⟩

theorem close (u : Form s x) (v : Form s y) (l : Fixed f x a) (r : Fixed f y b)
    (g : origin < d) : ∃ t c, Stage s x y t ∧ Fixed f t c ∧ Near d c b :=
  let ⟨_,⟨_,k,w⟩,h⟩ := approach (reached _ _ _ _) (fun _ => next v r) (first u v l r) g
  ⟨_,_,k,w,h⟩

end Positions
end

/-! Three distinct contributors witness the right to ask. Regrouping preserves that
right even though the terms themselves can change. -/
section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

def Different (i j k : Word) := ¬Eqv i j ∧ ¬Eqv i k ∧ ¬Eqv j k

def Witnesses (p x y : Word) :=
  ∃ i j k, Uses p i ∧ Uses x j ∧ Uses y k ∧ Different i j k

def Ask (s p x y : Word) :=
  Form s p ∧ Form s x ∧ Form s y ∧ ¬Grammar.Same s p x ∧
    ¬Grammar.Same s p y ∧ ¬Grammar.Same s x y ∧ Witnesses p x y

theorem Ask.reverse (h : Ask s p x y) : Ask s p y x := by
  obtain ⟨a,b,c,d,e,g,i,j,k,l,m,n,t,w,h⟩ := h
  exact ⟨a,c,b,e,d,fun u => g u.symm,i,k,j,l,n,m,w,t,fun v => h v.symm⟩

variable [Cases]

theorem Ask.change (h : Ask s p x y) (a : Grammar.Same s p q)
    (b : Grammar.Same s x u) (c : Grammar.Same s y v) : Ask s q u v := by
  obtain ⟨_,_,_,d,e,g,i,j,k,l,m,n,t⟩ := h
  exact ⟨a.formed.2,b.formed.2,c.formed.2,fun r => d (a.trans (r.trans b.symm)),
    fun r => e (a.trans (r.trans c.symm)),fun r => g (b.trans (r.trans c.symm)),
    i,j,k,(a.preserves _).mp l,(b.preserves _).mp m,(c.preserves _).mp n,t⟩

omit [Cases] in
theorem differentName {C : Scope} {i j k : C.X → Word}
    (a : Named C i) (b : Named C j) (c : Named C k) :
    Definable C (fun w => Different (i w) (j w) (k w)) :=
  (a.eq b).not.and ((a.eq c).not.and (b.eq c).not)

theorem inputs {C : Scope} {s p x y : C.X → Word}
    (t : Named C s) (a : Named C p) (b : Named C x) (c : Named C y) :
    Definable C (fun u => Ask (s u) (p u) (x u) (y u)) := by
  unfold Ask Witnesses
  apply (formName t a).and
  apply (formName t b).and
  apply (formName t c).and
  apply (sameName t a b).not.and
  apply (sameName t a c).not.and
  apply (sameName t b c).not.and
  apply Definable.someN Cases.em
  apply Definable.someN Cases.em
  apply Definable.someN Cases.em
  have i := (Named.latest C).moreN.moreN
  have j := (Named.latest C.moreN).moreN
  have k := Named.latest C.moreN.moreN
  exact (usesName a.moreN.moreN.moreN i).and ((usesName b.moreN.moreN.moreN j).and
    ((usesName c.moreN.moreN.moreN k).and (differentName i j k)))

theorem questions (s : Word) : Triple (Ask s) := fun a b c => inputs (.given s) a b c

end Answers
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
