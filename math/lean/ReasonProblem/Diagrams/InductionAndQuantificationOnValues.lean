import ReasonProblem.Diagrams.CalculationsOnClasses

/-! Replace an arbitrary term by the number it names, using zero for invalid inputs.
Addition, multiplication and the next number all have formulas for their outputs. -/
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
variable [Cases] {C : Scope} {a b : C.X → Size} {w : C.X → Word}

def value (x : Word) : Size :=
  ⟨fun u => (Number x ∧ Eqv x u) ∨ (¬Number x ∧ Eqv blank u),by
    rcases Cases.em (Number x) with k|k
    · exact ⟨x,k,fun _ => ⟨fun v => ((v.resolve_right fun t => t.1 k)).2,
        fun t => .inl ⟨k,t⟩⟩⟩
    exact ⟨blank,start,fun _ => ⟨fun v => (v.resolve_left fun t => k t.1).2,
      fun t => .inr ⟨k,t⟩⟩⟩⟩

theorem valid {x : Word} (k : Number x) : (value x).atTerm x :=
  .inl ⟨k,.self _⟩

theorem namedValue (h : Named C w) : Numeric C (fun i => value (w i)) := by
  intro D f x k
  have m := f.term h
  have t := numberName m
  exact Definable.or Cases.em (t.and (m.eq k)) (t.not.and ((Named.given _).eq k))

namespace Numeric

theorem next (t : Numeric C a) : Numeric C (fun u => (a u).next) := by
  intro D f x k
  apply Definable.someN Cases.em
  exact ((t.shift f).moreN.atWord (.latest _)).and ((tickName (.latest _)).eq k.moreN)

theorem op {r : Word → Word → Word → Prop} (g : Triple r) (j : Binary r)
    (t : Numeric C a) (v : Numeric C b) :
    Numeric C (fun u => Size.apply g j (a u) (b u)) := by
  intro D f x k
  apply Definable.someN Cases.em
  apply Definable.someN Cases.em
  have l := (Named.latest D).moreN
  have m := Named.latest D.moreN
  exact ((t.shift f).moreN.moreN.atWord l).and
    (((v.shift f).moreN.moreN.atWord m).and (g l m k.moreN.moreN))

theorem plus (t : Numeric C a) (v : Numeric C b) :
    Numeric C (fun u => (a u).plus (b u)) := op addName adds t v

theorem times (t : Numeric C a) (v : Numeric C b) :
    Numeric C (fun u => (a u).times (b u)) := op multiplyName multiplies t v

end Numeric
end

/-! A single formula for a test on values cannot distinguish values with the same
names. This permits induction over the represented numbers without a quotient or a
choice of names. -/
section
def Condition (p : Size → Prop) :=
  ∀ ⦃C : Scope⦄ {x : C.X → Size}, Numeric C x → Definable C (fun u => p (x u))

def copied : Scope :=
  ⟨Bool,Word,Sign,fun _ => id,fun _ => id,id,id,fun _ _ => rfl,fun _ _ => rfl⟩

variable {a b : Size} {p : Size → Prop}

theorem Condition.shift (f : Condition p) (e : a.Same b) : p a ↔ p b := by
  let y : Bool → Size := fun u => if u then a else b
  have h (u : Bool) : a.Same (y u) := by
    cases u
    · exact e
    exact .refl _
  have m : Numeric copied y := by
    intro D t w k
    exact ((Numeric.given a).atWord k).change fun u => h _ _
  obtain ⟨g,t⟩ := f m
  exact (t true).symm.trans (t false)

theorem Condition.atAll [Cases] (f : Condition p) :
    (∀ x, p (value x)) ↔ ∀ n, p n := by
  refine ⟨fun k n => ?_,fun t _ => t _⟩
  obtain ⟨x,l⟩ := n.repr
  exact (f.shift (Size.sameOf (valid (Size.counts l)) l)).mp (k x)

theorem Condition.induct [Cases] (f : Condition p) (h : p Size.zero)
    (k : ∀ x, p x → p x.next) : ∀ x, p x := by
  have q : FormulaOn (fun x => p (value x)) :=
    f (namedValue (.latest _))
  have j : ∀ x, Number x → p (value x) := by
    refine everyNumber q ((f.shift (Size.sameOf Size.namedZero (valid start))).mp h) ?_
    intro x n v
    exact (f.shift (Size.sameOf (Size.nextAt (valid n)) (valid n.step))).mp (k _ v)
  intro u
  obtain ⟨x,l⟩ := u.repr
  exact (f.shift (Size.sameOf (valid (Size.counts l)) l)).mp (j _ (Size.counts l))
end

/-! A formula may quantify over internal numerical values. Its quantification
expands to a quantifier over terms. -/
section
variable {C D : Scope}

def Change.fixed (u : C.X) (D : Scope) : Change C D :=
  ⟨fun _ => u,fun _ => .given _,fun _ => .given _⟩

def Family (C : Scope) (p : C.X → Size → Prop) :=
  ∀ ⦃D : Scope⦄ (f : Change C D) {x : D.X → Size}, Numeric D x →
    Definable D (fun u => p (f.back u) (x u))

namespace Family

variable {p : C.X → Size → Prop}

theorem each (h : Family C p) (u : C.X) : Condition (p u) :=
  fun ⦃D⦄ {_} x => h (.fixed u D) x

theorem all [Cases] (h : Family C p) : Definable C (fun u => ∀ n, p u n) :=
  (Definable.allN (r := fun u x => p u (value x))
    (h (.moreN _) (namedValue (.latest _)))).change fun u => (h.each u).atAll

theorem some [Cases] (h : Family C p) : Definable C (fun u => ∃ n, p u n) := by
  apply (Definable.someN (r := fun u x => p u (value x)) Cases.em
    (h (.moreN _) (namedValue (.latest _)))).change
  intro u
  refine ⟨fun ⟨x,t⟩ => ⟨_,t⟩,?_⟩
  rintro ⟨n,t⟩
  obtain ⟨_,l⟩ := n.repr
  exact ⟨_,((h.each u).shift (Size.sameOf l (valid (Size.counts l)))).mp t⟩

end Family
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
