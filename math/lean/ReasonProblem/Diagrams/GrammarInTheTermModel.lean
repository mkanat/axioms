import ReasonProblem.Diagrams.StabilityMargins

/-! Interpret each grammatical test by the predicate letters of the model. The terms
in a test may be general internal names. -/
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
open Space
namespace Grammar

open FiniteProof

def Mark (t : Word) := ∀ i, Reflection.Closed alphabet grammar (Has i) → Has i t

abbrev Listed (s i : Word) := Mark (listed s i)
abbrev Form (s p : Word) := Mark (form s p)
abbrev Uses (p i : Word) := Mark (uses p i)
abbrev Same (s p q : Word) := Mark (same s p q)
abbrev Later (p y t : Word) := Mark (later p y t)

theorem tests {N V : Type} (ρ : N → Word) (δ : V → Sign) (t : Pattern N) :
    Means (permitted t) ρ δ ↔ Mark (replace ρ t) := by
  have h (i : Sign) :=
    (closedTest (grammar.change Empty.elim) ρ (place δ i) none).trans
      (grammar.changed (ρ := Empty.elim) alphabet (Has i) (fun j => j.elim))
  exact forall_congr' fun i => imp_congr (h i) Iff.rfl

theorem check : Test Mark := by
  intro C x n
  obtain ⟨t,h⟩ := n
  exact ⟨permitted t,fun u => (tests _ _ _).trans ((congrArg Mark (h u)).to_iff)⟩

theorem pointName {C : Scope} {x : C.X → Word} (n : Named C x) :
    Named C (fun u => point (x u)) := (Named.given blank).pair n

theorem bracketName {C : Scope} {x y : C.X → Word} (n : Named C x) (m : Named C y) :
    Named C (fun u => bracket (x u) (y u)) := (Named.given (tick blank)).pair (n.pair m)

theorem listName : Link Listed := fun x y =>
  check ((Named.given (Raw.spell Ink.name)).pair (x.pair y))
theorem formName : Link Form := fun x y =>
  check ((Named.given (Raw.spell Ink.literal)).pair (x.pair y))
theorem usesName : Link Uses := fun x y =>
  check ((Named.given (Raw.spell Ink.pair)).pair (x.pair y))
theorem sameName : Triple Same := fun x y z =>
  check ((Named.given (Raw.spell Ink.same)).pair (x.pair (y.pair z)))
theorem laterName : Triple Later := fun x y z =>
  check ((Named.given (Raw.spell Ink.asks)).pair (x.pair (y.pair z)))

end Grammar
end

/-! The grammar is unchanged. The following projection names serve only to read its
fixed finite list of rules. -/
section
open Space
namespace Grammar

def Stocks (U : Word → Prop) :=
  (∀ i s, U (listed (.pair i s : Word) i)) ∧
  (∀ j s i : Word, U (listed s i) → U (listed (.pair j s) i))

def Forms (U : Word → Prop) :=
  (∀ s i : Word, U (listed s i) → U (form s (point i))) ∧
  (∀ s x y : Word, U (form s x) → U (form s y) → U (form s (bracket x y)))

def Contributors (U : Word → Prop) :=
  (∀ i : Word, U (uses (point i) i)) ∧
  (∀ x y i : Word, U (uses x i) → U (uses (bracket x y) i)) ∧
  (∀ x y i : Word, U (uses y i) → U (uses (bracket x y) i))

def Identities (U : Word → Prop) :=
  (∀ s x : Word, U (form s x) → U (same s x x)) ∧
  (∀ s x y : Word, U (same s x y) → U (same s y x)) ∧
  (∀ s x y z : Word, U (same s x y) → U (same s y z) → U (same s x z)) ∧
  (∀ s x y u v : Word, U (same s x u) → U (same s y v) →
    U (same s (bracket x y) (bracket u v)))

def Exchanges (U : Word → Prop) :=
  (∀ s x y : Word, U (form s x) → U (form s y) → U (same s (bracket x y) (bracket y x))) ∧
  (∀ s x y a b : Word, U (form s x) → U (form s y) → U (form s a) → U (form s b) →
    U (same s (bracket (bracket x y) (bracket a b))
      (bracket (bracket x a) (bracket y b)))) ∧
  (∀ s x : Word, U (form s x) → U (same s (bracket x x) x))

def Moves (U : Word → Prop) :=
  (∀ p y : Word, U (later p y (bracket p y))) ∧
  (∀ p y t : Word, U (later p y t) → U (later p y (bracket t y)))

def RulesFor (U : Word → Prop) :=
  Stocks U ∧ Forms U ∧ Contributors U ∧ Identities U ∧ Exchanges U ∧ Moves U

theorem exactRules (U : Word → Prop) :
    Reflection.Closed alphabet grammar U ↔ RulesFor U := Iff.rfl

end Grammar
end

/-! Universally quantified tests are closed under the grammatical rules. Conversely
a definable row closed under the rules contains every internal mark. -/
section
open Space
namespace Grammar

theorem rules : RulesFor Mark := by
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩,⟨?_,?_,?_⟩,⟨?_,?_,?_,?_⟩,⟨?_,?_,?_⟩,?_,?_⟩
  · exact fun i s _ c => ((exactRules _).mp c).1.1 i s
  · exact fun j s i t r c => ((exactRules _).mp c).1.2 j s i (t r c)
  · exact fun s i t r c => ((exactRules _).mp c).2.1.1 s i (t r c)
  · exact fun s x y h k r c => ((exactRules _).mp c).2.1.2 s x y (h r c) (k r c)
  · exact fun i _ c => ((exactRules _).mp c).2.2.1.1 i
  · exact fun x y i h r c => ((exactRules _).mp c).2.2.1.2.1 x y i (h r c)
  · exact fun x y i h r c => ((exactRules _).mp c).2.2.1.2.2 x y i (h r c)
  · exact fun s x h r c => ((exactRules _).mp c).2.2.2.1.1 s x (h r c)
  · exact fun s x y h r c => ((exactRules _).mp c).2.2.2.1.2.1 s x y (h r c)
  · exact fun s x y z h k r c => ((exactRules _).mp c).2.2.2.1.2.2.1 s x y z (h r c) (k r c)
  · exact fun s x y a b h k r c => ((exactRules _).mp c).2.2.2.1.2.2.2 s x y a b (h r c) (k r c)
  · exact fun s x y h k r c => ((exactRules _).mp c).2.2.2.2.1.1 s x y (h r c) (k r c)
  · exact fun s x y a b h k l m r c =>
      ((exactRules _).mp c).2.2.2.2.1.2.1 s x y a b (h r c) (k r c) (l r c) (m r c)
  · exact fun s x h r c => ((exactRules _).mp c).2.2.2.2.1.2.2 s x (h r c)
  · exact fun p y _ c => ((exactRules _).mp c).2.2.2.2.2.1 p y
  exact fun p y t h r c => ((exactRules _).mp c).2.2.2.2.2.2 p y t (h r c)

theorem least [Cases] {p : Word → Prop} (q : Test p) (h : RulesFor p) {x} (g : Mark x) : p x := by
  obtain ⟨i,k⟩ := q.row
  let f : Copy alphabet alphabet :=
    ⟨Eq,fun x => ⟨x,rfl⟩,rfl,fun l r => congrArg₂ Pattern.pair l r⟩
  have d : f.Trace (Has i) p := by
    intro x y l
    exact (k _).trans (congrArg p (show x = y from l)).to_iff
  exact (k _).mp (g i (f.pulls d grammar _ _ (fun t => t.elim) ((exactRules _).mpr h)))

end Grammar
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
