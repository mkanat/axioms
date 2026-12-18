import ReasonProblem.Diagrams.InternalPositiveGaps

/-! A ratio is specified by two numbers in a context. Weak comparison, equality and
midpoint formation therefore have formulas. -/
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
open Size Fraction
variable [Cases]

structure Measured (C : Scope) (p : C.X → Fraction) : Prop where
  top : Numeric C (fun u => (p u).num)
  base : Numeric C (fun u => (p u).den)

namespace Measured
variable {C D : Scope} {p q : C.X → Fraction} {n : C.X → Size}

theorem given (w : Fraction) : Measured C (fun _ => w) :=
  ⟨.given _,.given _⟩

theorem shift (m : Measured C p) (f : Change C D) : Measured D (fun u => p (f.back u)) :=
  ⟨m.top.shift f,m.base.shift f⟩

theorem moreN (m : Measured C p) : Measured C.moreN (fun u => p u.1) := m.shift (.moreN _)
theorem moreP (m : Measured C p) : Measured C.moreP (fun u => p u.1) := m.shift (.moreP _)

theorem ofNumber (g : Numeric C n) : Measured C (fun u => whole (n u)) :=
  ⟨g,.given _⟩

theorem copies (m : Measured C p) (g : Numeric C n) :
    Measured C (fun u => (p u).copies (n u)) :=
  ⟨m.top.times g,m.base⟩

theorem le (m : Measured C p) (l : Measured C q) : Definable C (fun u => p u ≤ q u) :=
  (m.top.times l.base).le (l.top.times m.base)
theorem lt (m : Measured C p) (l : Measured C q) : Definable C (fun u => p u < q u) :=
  (m.top.times l.base).lt (l.top.times m.base)
theorem eq (m : Measured C p) (l : Measured C q) : Definable C (fun u => Equal (p u) (q u)) :=
  (m.le l).and (l.le m)

theorem plus (m : Measured C p) (l : Measured C q) :
    Measured C (fun u => p u + q u) :=
  ⟨(m.top.times l.base).plus (l.top.times m.base),m.base.times l.base⟩

theorem half (m : Measured C p) : Measured C (fun u => (p u).half) :=
  ⟨m.top,m.base.plus m.base⟩

theorem mid (m : Measured C p) (l : Measured C q) :
    Measured C (fun u => Fraction.mid (p u) (q u)) :=
  (m.plus l).half

end Measured
end

/-! Range over ratios using two numerical variables. The positive denominator is one
tick above the second variable. -/
section
open Size Fraction
variable [Cases] {C : Scope} {p : C.X → Fraction → Prop}

def MeasureTest (C : Scope) (p : C.X → Fraction → Prop) :=
  ∀ ⦃D : Scope⦄ (f : Change C D) {x : D.X → Fraction}, Measured D x →
    Definable D (fun u => p (f.back u) (x u))

namespace MeasureTest
def pair (n d : Size) : Fraction := ⟨n,d.next,afterZero _⟩

theorem sameNames (g : MeasureTest C p) (u : C.X) (a b : Fraction)
    (l : Size.Same a.num b.num) (r : Size.Same a.den b.den) : p u a ↔ p u b := by
  let w := fun k : Bool => if k then a else b
  have m : Measured copied w := by
    constructor
    · intro D f z h
      apply ((Numeric.given a.num).atWord h).change
      intro i
      change a.num.atTerm (z i) ↔ (w (f.back i)).num.atTerm (z i)
      cases f.back i
      · exact l _
      exact Iff.rfl
    intro D f z h
    apply ((Numeric.given a.den).atWord h).change
    intro i
    change a.den.atTerm (z i) ↔ (w (f.back i)).den.atTerm (z i)
    cases f.back i
    · exact r _
    exact Iff.rfl
  obtain ⟨_,s⟩ := g (.fixed u _) m
  exact (s true).symm.trans (s false)

theorem all (g : MeasureTest C p) : Definable C (fun u => ∀ a, p u a) := by
  have h : Definable C (fun u => ∀ n d, p u (pair n d)) := by
    apply Family.all
    intro D f n i
    apply Family.all
    intro E k d j
    exact g (f.thenGo k) (x := fun v => pair (n (k.back v)) (d v)) ⟨i.shift k,j.next⟩
  apply h.change
  intro u
  refine ⟨fun t a => ?_,fun t _ _ => t _⟩
  obtain ⟨k,e⟩ := positivePart _ a.pos
  exact (g.sameNames u a (pair a.num k) (.refl _) e).mpr (t _ _)

theorem some (g : MeasureTest C p) : Definable C (fun u => ∃ a, p u a) := by
  have h : Definable C (fun u => ∃ n d, p u (pair n d)) := by
    apply Family.some
    intro D f n i
    apply Family.some
    intro E k d j
    exact g (f.thenGo k) (x := fun v => pair (n (k.back v)) (d v)) ⟨i.shift k,j.next⟩
  apply h.change
  intro u
  refine ⟨fun ⟨_,_,t⟩ => ⟨_,t⟩,?_⟩
  rintro ⟨a,t⟩
  obtain ⟨k,e⟩ := positivePart _ a.pos
  exact ⟨_,_,(g.sameNames u a (pair a.num k) (.refl _) e).mp t⟩

end MeasureTest
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
