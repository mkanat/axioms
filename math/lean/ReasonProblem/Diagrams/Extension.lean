import ReasonProblem.Diagrams.Tables

/-! No bounded Separation with a power set of the original natural numbers, in
any extensional presentation by predicates that preserves the old diagrams. The
parameters and numerical vocabulary are finite tuples. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D O V : Type} {E M : D → D → Prop} {r : Law O}

/-- A context is formed by a finite number of one-slot extensions. -/
inductive Context : Type → Prop where
  | empty : Context Empty
  | add {V : Type} : Context V → Context (Option V)

theorem Context.pack (h : Context V) (P : V → D → Prop) (give : ∀ v, ∃ d, P v d) :
    ∃ f : V → D, ∀ v, P v (f v) := by
  induction h with
  | empty => exact ⟨Empty.elim,fun v => v.elim⟩
  | add _ ih =>
    obtain ⟨f,k⟩ := ih (fun v => P (some v)) (fun v => give (some v))
    obtain ⟨z,p⟩ := give none
    refine ⟨place f z,?_⟩
    rintro (_|i)
    · exact p
    exact k i

structure Scheme (M : D → D → Prop) (r : Law O) (V : Type) where
  names : Bit → D → Prop
  onto : ∀ y, ∃ s, names s y
  congruent : ∀ s x y, names s x → SameIn M x y → names s y
  agrees : ∀ s x y, names s x → names s y → ∀ z, M x z ↔ M y z
  bits : ∀ s t, (∀ n, s n ↔ t n) → ∀ x, names s x → names t x
  params : V → Bit
  domain : Query O Empty (Option V)
  incidence : Query O Empty (Option (Option V))
  valid : ∀ s, Eval r domain Empty.elim (place params s) ↔ ∃ x, names s x
  incident : ∀ s c y, names c y →
    (Eval r incidence Empty.elim (place (place params c) s) ↔ ∃ x, names s x ∧ M x y)

namespace Scheme
variable (A : Scheme M r V) (B : OldPart E M) {w p : D}

def realise (ex : Extensional M) (h : B.copy omega w) (k : HasPower M w p)
    (t : O → D) (s : V → D) (copies : ∀ o, B.copy (table (r o)) (t o))
    (inputs : ∀ i, B.copy (segment (A.params i)) (s i)) :
    Codes (B.frame ex h k r t s copies) V where
  names := A.names
  onto := A.onto
  congruent := A.congruent
  agrees := A.agrees
  bits := A.bits
  params := A.params
  slots := predicateSlot
  available := fun i => B.available h k (inputs i)
  domain := A.domain
  incidence := A.incidence
  valid := A.valid
  incident := A.incident

include A in
theorem obstruction (op : Context O) (args : Context V) (nums : Numerals r)
    (ex : Extensional M) (h : B.copy omega w) (k : HasPower M w p) :
    ¬LimitedSeparation E M := by
  obtain ⟨t,c⟩ := op.pack (fun o => B.copy (table (r o))) (fun _ => B.total _)
  obtain ⟨s,i⟩ := args.pack (fun j => B.copy (segment (A.params j))) (fun _ => B.total _)
  exact (A.realise B ex h k t s c i).no_limited_separation nums
    (B.ordinals ex h k r t s c) limited_atoms

include A B in
theorem no_extension (op : Context O) (args : Context V) (nums : Numerals r)
    (ex : Extensional M) (sep : LimitedSeparation E M) :
    ¬∀ a, ∃ b, HasPower M a b := by
  intro all
  obtain ⟨w,h⟩ := B.total omega
  obtain ⟨p,k⟩ := all w
  exact A.obstruction B op args nums ex h k sep

end Scheme

end ReasonProblem.Diagrams.Coding
