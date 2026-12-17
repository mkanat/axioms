import ReasonProblem.Diagrams.FalseAnswer

/-! Open contexts for tracking definability in the term model. A term or a
predicate letter must be supplied by one expression for the entire context.
Free parameters are allowed. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof

structure Scope where
  X : Type
  N : Type
  V : Type
  terms : X → N → Word
  letters : X → V → Sign
  names : Word → N
  rows : Sign → V
  nameAt : ∀ u t, terms u (names t) = t
  rowAt : ∀ u i, letters u (rows i) = i

def plain : Scope :=
  ⟨Unit,Word,Sign,fun _ => id,fun _ => id,id,id,fun _ _ => rfl,fun _ _ => rfl⟩

def Scope.moreN (C : Scope) : Scope :=
  ⟨C.X × Word,Option C.N,C.V,fun u => place (C.terms u.1) u.2,fun u => C.letters u.1,
    fun t => some (C.names t),C.rows,fun u => C.nameAt u.1,fun u => C.rowAt u.1⟩

def Scope.moreP (C : Scope) : Scope :=
  ⟨C.X × Sign,C.N,Option C.V,fun u => C.terms u.1,fun u => place (C.letters u.1) u.2,
    C.names,fun i => some (C.rows i),fun u => C.nameAt u.1,fun u => C.rowAt u.1⟩

def Named (C : Scope) (x : C.X → Word) := ∃ t, ∀ u, replace (C.terms u) t = x u
def Letter (C : Scope) (i : C.X → Sign) := ∃ j, ∀ u, C.letters u j = i u
def Definable (C : Scope) (p : C.X → Prop) :=
  ∃ f : Sentence C.N C.V, ∀ u, Means f (C.terms u) (C.letters u) ↔ p u

variable {C : Scope} {x y : C.X → Word} {i : C.X → Sign}

theorem Named.given (x : Word) : Named C (fun _ => x) :=
  ⟨.var (C.names x),fun _ => C.nameAt _ _⟩
theorem Letter.given (i : Sign) : Letter C (fun _ => i) :=
  ⟨C.rows i,fun _ => C.rowAt _ _⟩

theorem Named.latest (C : Scope) : Named C.moreN (fun u => u.2) := ⟨head,fun _ => rfl⟩
theorem Letter.latest (C : Scope) : Letter C.moreP (fun u => u.2) := ⟨none,fun _ => rfl⟩

theorem Named.moreN (h : Named C x) : Named C.moreN (fun u => x u.1) := by
  obtain ⟨t,k⟩ := h
  exact ⟨up t,fun u => (combine shift (place (C.terms u.1) u.2) t).trans (k u.1)⟩

theorem Named.moreP (h : Named C x) : Named C.moreP (fun u => x u.1) :=
  let ⟨t,k⟩ := h
  ⟨t,fun u => k u.1⟩

theorem Letter.moreN (h : Letter C i) : Letter C.moreN (fun u => i u.1) :=
  let ⟨j,k⟩ := h
  ⟨j,fun u => k u.1⟩

theorem Letter.moreP (h : Letter C i) : Letter C.moreP (fun u => i u.1) :=
  let ⟨j,k⟩ := h
  ⟨some j,fun u => k u.1⟩

theorem Named.pair (p : Named C x) (q : Named C y) :
    Named C (fun u => .pair (x u) (y u)) :=
  let ⟨s,h⟩ := p
  let ⟨t,k⟩ := q
  ⟨.pair s t,fun u => congrArg₂ Pattern.pair (h u) (k u)⟩

theorem Named.eq (p : Named C x) (q : Named C y) :
    Definable C (fun u => Eqv (x u) (y u)) := by
  obtain ⟨s,h⟩ := p
  obtain ⟨t,k⟩ := q
  refine ⟨.eq s t,fun u => ?_⟩
  dsimp only
  rw [← h,← k]
  exact Iff.rfl

theorem Letter.read (a : Letter C i) (b : Named C x) :
    Definable C (fun u => Has (i u) (x u)) := by
  obtain ⟨j,h⟩ := a
  obtain ⟨t,k⟩ := b
  refine ⟨.bit j t,fun u => ?_⟩
  dsimp only
  rw [← h,← k]
  exact Iff.rfl

end Henkin

end ReasonProblem.Diagrams.Reflection
