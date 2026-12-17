import ReasonProblem.Diagrams.Scopes

/-! Explicit formulas for the predicates used in comprehension and induction.
Existential quantifiers and disjunctions are expanded with the classical
abbreviations of the proof language. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Definable
variable {C : Scope} {p q : C.X → Prop}

theorem change (h : Definable C p) (g : ∀ u, p u ↔ q u) : Definable C q :=
  let ⟨f,k⟩ := h
  ⟨f,fun u => (k u).trans (g u)⟩

theorem bottom (C : Scope) : Definable C (fun _ => False) := ⟨.absurd,fun _ => Iff.rfl⟩
theorem not (a : Definable C p) : Definable C (fun u => ¬p u) :=
  let ⟨f,h⟩ := a
  ⟨negF f,fun u => not_congr (h u)⟩
theorem and (a : Definable C p) (b : Definable C q) : Definable C (fun u => p u ∧ q u) :=
  let ⟨f,h⟩ := a
  let ⟨g,k⟩ := b
  ⟨.and f g,fun u => and_congr (h u) (k u)⟩
theorem imp (a : Definable C p) (b : Definable C q) : Definable C (fun u => p u → q u) :=
  let ⟨f,h⟩ := a
  let ⟨g,k⟩ := b
  ⟨.imp f g,fun u => imp_congr (h u) (k u)⟩
theorem iff (a : Definable C p) (b : Definable C q) : Definable C (fun u => p u ↔ q u) :=
  ((a.imp b).and (b.imp a)).change (fun _ => ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩)

theorem allN {r : C.X → Word → Prop} (h : Definable C.moreN (fun u => r u.1 u.2)) :
    Definable C (fun u => ∀ x, r u x) :=
  let ⟨p,k⟩ := h
  ⟨.allN p,fun u => forall_congr' fun x => k (u,x)⟩

theorem allP {r : C.X → Sign → Prop} (h : Definable C.moreP (fun u => r u.1 u.2)) :
    Definable C (fun u => ∀ i, r u i) :=
  let ⟨p,k⟩ := h
  ⟨.allP p,fun u => forall_congr' fun i => k (u,i)⟩

variable (em : Space.ClassicalCases)
include em

theorem or (a : Definable C p) (b : Definable C q) : Definable C (fun u => p u ∨ q u) :=
  (a.not.imp b).change fun _ =>
    ⟨fun h => (em _).elim Or.inl (fun k => Or.inr (h k)),
      fun h g => h.elim (fun t => (g t).elim) id⟩

theorem someN {r : C.X → Word → Prop} (h : Definable C.moreN (fun u => r u.1 u.2)) :
    Definable C (fun u => ∃ x, r u x) :=
  (allN (r := fun u x => ¬r u x) h.not).not.change fun _ =>
    ⟨fun k => (em _).elim id (fun e => (k fun x h => e ⟨x,h⟩).elim),
      fun ⟨x,h⟩ f => f x h⟩

theorem someP {r : C.X → Sign → Prop} (h : Definable C.moreP (fun u => r u.1 u.2)) :
    Definable C (fun u => ∃ i, r u i) :=
  (allP (r := fun u i => ¬r u i) h.not).not.change fun _ =>
    ⟨fun k => (em _).elim id (fun e => (k fun i h => e ⟨i,h⟩).elim),
      fun ⟨i,h⟩ f => f i h⟩

end Definable

def FormulaOn (R : Word → Prop) := Definable plain.moreN (fun u => R u.2)

namespace FormulaOn
variable {R : Word → Prop} (em : Space.ClassicalCases)
include em

theorem realizes (h : FormulaOn R) : ∃ i, ∀ x, Has i x ↔ R x := by
  obtain ⟨p,t⟩ := h
  obtain ⟨i,f⟩ := comprehension em p (plain.terms ()) (plain.letters ())
  exact ⟨i,fun x => (f x).trans (t ((),x))⟩

theorem induction (h : FormulaOn R) (a : R (.lit tip))
    (f : ∀ x y, R x → R y → R (.pair x y)) : ∀ t, R t := by
  obtain ⟨i,k⟩ := h.realizes em
  exact fun t => (k t).mp (induct em i ((k _).mpr a)
    (fun x y u v => (k _).mpr (f x y ((k x).mp u) ((k y).mp v))) t)

end FormulaOn

end Henkin

end ReasonProblem.Diagrams.Reflection
