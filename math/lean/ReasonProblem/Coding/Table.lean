import ReasonProblem.Coding.Lookups
import ReasonProblem.Derivation.Closure

/-! Reuse the finite positive rule tables. A formula for each entry
gives one for all finite stages, hence one for derivability. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Arity Selection Derivation

abbrev Binary (F : Count → Count → Count) :=
  ∀ {V : Type} {f g : Env V → Count}, Names f → Names g → Names (fun ρ => F (f ρ) (g ρ))

def advance (F : Count → Count → Count) (a : Count) :=
  key (next (firstPart a)) (F (firstPart a) (secondPart a))

theorem atStep (F : Count → Count → Count) (z : Count) : ∀ n,
    Attach.iterate (key zero z) (advance F) n = key n (Attach.recOn z F n) := by
  refine Attach.every (fun n => Attach.iterate (key zero z) (advance F) n =
    key n (Attach.recOn z F n)) rfl ?_
  intro n e
  rw [Attach.pair_at,e]
  unfold advance Attach.recOn
  rw [firstPart_key,secondPart_key,Attach.continue_at]

def Names.recur {V : Type} {f g : Env V → Count} {F : Count → Count → Count}
    (op : Binary F) (a : Names f) (b : Names g) :
    Names (fun ρ => Attach.recOn (f ρ) F (g ρ)) := by
  have steps := Names.iterate (F := advance F) (fun t =>
    t.left.more.couple (op t.left t.right)) (Names.base.couple a) b
  constructor
  apply steps.right.graph.byIff
  intro ρ
  rw [atStep,secondPart_key]

variable {Row : Type} {read : Count → Row}

structure Field (read : Count → Row) where
  entry : Entry read
  named : Numeric (fun i => entry.item (read i))

structure System (read : Count → Row) where
  rules : Rules read
  update : ∀ {V : Type} {f g h : Env V → Count}, Names f → Names g → Names h →
    Names (fun ρ => rules.add (read (f ρ)) (g ρ) (h ρ))

namespace System
def record (x : Field read) : System read :=
  ⟨.record x.entry,fun a _ z => (x.named a).adjoin z⟩

def require (x : Field read) (r : System read) : System read :=
  ⟨.require x.entry r.rules,fun {_ f g _} a d z =>
    Names.letIn (F := fun ρ w => (Rules.require x.entry r.rules).add (read (f ρ)) (g ρ) w) z <|
      Names.ifAnswer ((x.named a.up).present d.up) (r.update a.up d.up Names.last) Names.last⟩

def both (r s : System read) : System read :=
  ⟨.both r.rules s.rules,fun {_ f g _} a d z =>
    Names.letIn (F := fun ρ w => s.rules.add (read (f ρ)) (g ρ) w)
      (r.update a d z) (s.update a.up d.up Names.last)⟩

def stages (r : System read) : Numeric r.rules.table :=
  fun n => Names.recur (F := fun i d => r.rules.add (read (firstPart i)) d d)
    (fun {_ _ g} i d =>
      Names.letIn (F := fun ρ k => r.rules.add (read k) (g ρ) (g ρ)) i.left <|
      Names.letIn (F := fun ρ z => r.rules.add (read (here ρ)) z z) d.up <|
        r.update Names.last.up Names.last Names.last) Names.base n

def derived (r : System read) {V : Type} {f : Env V → Count} (a : Names f) :
    States (fun ρ => r.rules.Derived (f ρ)) := by
  unfold Rules.Derived
  apply States.someValue
  exact a.up.present (r.stages Names.last)

end System
end ReasonProblem.Describe
