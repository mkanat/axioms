import ReasonProblem.Diagrams.Iteration

/-! Assemble the graph test by the actual constructors of the first-order
language. Its two parameters are the old empty set and the old natural numbers.
-/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Internal

structure Test (V : Type) where
  text : Formula V
  meaning : (V → Value) → Prop
  reads : ∀ ρ, Holds Eqv Inside text ρ ↔ meaning ρ

variable {V : Type}

def eq (i j : V) : Test V := ⟨.equal i j,fun ρ => Eqv (ρ i) (ρ j),fun _ => Iff.rfl⟩
def mem (i j : V) : Test V := ⟨.member i j,fun ρ => Inside (ρ i) (ρ j),fun _ => Iff.rfl⟩

def and (p q : Test V) : Test V :=
  ⟨.and p.text q.text,fun ρ => p.meaning ρ ∧ q.meaning ρ,fun ρ => and_congr (p.reads ρ) (q.reads ρ)⟩

def or (p q : Test V) : Test V :=
  ⟨.or p.text q.text,fun ρ => p.meaning ρ ∨ q.meaning ρ,fun ρ => or_congr (p.reads ρ) (q.reads ρ)⟩

def imp (p q : Test V) : Test V :=
  ⟨.imp p.text q.text,fun ρ => p.meaning ρ → q.meaning ρ,fun ρ => imp_congr (p.reads ρ) (q.reads ρ)⟩

def iff (p q : Test V) : Test V :=
  ⟨(and (imp p q) (imp q p)).text,fun ρ => p.meaning ρ ↔ q.meaning ρ,
    fun ρ => ((and (imp p q) (imp q p)).reads ρ).trans
      ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩⟩

def all (p : Test (Option V)) : Test V :=
  ⟨.all p.text,fun ρ => ∀ x, p.meaning (place ρ x),fun _ => forall_congr' fun _ => p.reads _⟩

def ex (p : Test (Option V)) : Test V :=
  ⟨.ex p.text,fun ρ => ∃ x, p.meaning (place ρ x),fun _ => exists_congr fun _ => p.reads _⟩

def up (i : V) := some (some i)

def subset (i j : V) := all (imp (mem none (some i)) (mem none (some j)))
def powers (i j : V) := all (iff (mem none (some j)) (subset none (some i)))
def successor (i j : V) := all (iff (mem none (some j))
  (or (mem none (some i)) (eq none (some i))))
def pairs (i j z : V) := all (iff (mem none (some z))
  (or (eq none (some i)) (eq none (some j))))

def ordered (i j z : V) : Test V := ex (ex
  (and (pairs (up i) (up i) (some none))
    (and (pairs (up i) (up j) none) (pairs (some none) none (up z)))))

def link (g i j : V) := ex (and (mem none (some g)) (ordered (some i) (some j) none))

def record (e w g i y : V) := and (imp (eq i e) (powers w y))
  (all (imp (successor none (some i))
    (ex (and (link (up g) (some none) none) (powers none (up y))))))

def path (e w g : V) := all (all (imp (link (up g) (some none) none)
  (record (up e) (up w) (up g) (some none) none)))

def iterate (e w i y : V) := ex (and (path (some e) (some w) none)
  (link none (some i) (some y)))

def query := iterate (up true) (up false) (some none) none

def parameters : Bool → Value
  | true => old empty
  | false => old omega

theorem formula (i y : Value) :
    Holds Eqv Inside query.text (place (place parameters i) y) ↔ Iterate i y :=
  query.reads _

def BoundsScheme := ∀ (V : Type) (p : Formula (Option (Option V))) (ρ : V → Value) (a : Value),
  let R := fun i y => Holds Eqv Inside p (place (place ρ i) y)
  FunctionalOn a R → ∃ b, ContainsOutputs a R b

theorem no_bounds_scheme (em : Cases) : ¬BoundsScheme := by
  intro scheme
  have f := iterate_function em
  have h := scheme Bool query.text parameters (old omega)
  apply no_bound_on_iterates
  have t := h ⟨fun i m => by
      obtain ⟨y,p⟩ := f.1 _ m
      exact ⟨y,(formula _ _).mpr p⟩,
    fun i m y z p q => f.2 _ m _ _ ((formula _ _).mp p) ((formula _ _).mp q)⟩
  obtain ⟨b,g⟩ := t
  refine ⟨b,fun i m => ?_⟩
  obtain ⟨y,p,k⟩ := g i m
  exact ⟨y,(formula _ _).mp p,k⟩

end Internal

end ReasonProblem.Diagrams.Extended
