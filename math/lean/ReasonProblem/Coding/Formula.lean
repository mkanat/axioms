import ReasonProblem.Coding.Double
import ReasonProblem.Logic.Meaning

/-! Construct ordinary first-order formulas, with proofs of their
interpretation. The function used for the specification is never
introduced into the written language. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Env (V : Type) := V → Count

variable {V W : Type}
def outer (ρ : Env (Option V)) : Env V := fun i => ρ (some i)
def here (ρ : Env (Option V)) := ρ none

open ClassicalProof

structure States {V : Type} (P : Env V → Prop) : Type 1 where
  shape : Kind
  text : Claim Closed V shape
  exactAt : ∀ ρ, Claim.trueAt noRoles ρ text ↔ P ρ
  negativeAt : ∀ ρ, Claim.trueAt noRoles ρ (change .empty text) ↔ ¬¬P ρ

structure Names {V : Type} (f : Env V → Count) : Type 1 where
  graph : States (fun ρ => f (outer ρ) = here ρ)

variable {P Q : Env V → Prop} {f g : Env V → Count}
namespace States
def byIff (a : States P) (h : ∀ ρ, P ρ ↔ Q ρ) : States Q :=
  ⟨_,a.text,fun ρ => (a.exactAt ρ).trans (h ρ),
    fun ρ => (a.negativeAt ρ).trans (Double.map (h ρ))⟩

def rename (a : States P) (σ : V → W) : States (fun ρ => P (fun i => ρ (σ i))) :=
  ⟨_,Claim.sub (fun i => .var (σ i)) a.text,fun ρ =>
    (Claim.truth_sub noRoles a.text (ρ := fun i => ρ (σ i)) (fun _ => rfl)).trans (a.exactAt _),by
    intro ρ
    have e := sub_change (fun i => Expr.var (σ i)) .empty a.text
    rw [Claim.sub] at e
    rw [← e]
    exact (Claim.truth_sub noRoles _ (ρ := fun i => ρ (σ i)) (fun _ => rfl)).trans
      (a.negativeAt _)⟩

def up (a : States P) : States (fun ρ => P (outer ρ)) := a.rename some

def both (a : States P) (b : States Q) : States (fun ρ => P ρ ∧ Q ρ) :=
  ⟨_,.both a.text b.text,fun ρ => and_congr (a.exactAt ρ) (b.exactAt ρ),
    fun ρ => Double.both (a.negativeAt ρ) (b.negativeAt ρ)⟩

def either (a : States P) (b : States Q) : States (fun ρ => P ρ ∨ Q ρ) :=
  ⟨_,.either a.text b.text,fun ρ => or_congr (a.exactAt ρ) (b.exactAt ρ),
    fun ρ => Double.either (a.negativeAt ρ) (b.negativeAt ρ)⟩

def gives (a : States P) (b : States Q) : States (fun ρ => P ρ → Q ρ) :=
  ⟨_,.give a.text b.text,fun ρ => imp_congr (a.exactAt ρ) (b.exactAt ρ),
    fun ρ => Double.gives (a.negativeAt ρ) (b.negativeAt ρ)⟩

def no (a : States P) : States (fun ρ => ¬P ρ) :=
  ⟨_,.give a.text .empty,fun ρ => not_congr (a.exactAt ρ),
    fun ρ => Double.gives (a.negativeAt ρ) (Q := False) Iff.rfl⟩

def someValue {R : Env V → Count → Prop}
    (a : States (fun ρ => R (outer ρ) (here ρ))) : States (fun ρ => ∃ x, R ρ x) :=
  ⟨_,.witness a.text,fun ρ => exists_congr fun x => a.exactAt (bind ρ x),
    fun ρ => Double.someValue (P := R ρ) fun x => a.negativeAt (bind ρ x)⟩

def every {R : Env V → Count → Prop}
    (h : ∀ ρ, (∀ x, ¬¬R ρ x) → ¬¬∀ x, R ρ x)
    (a : States (fun ρ => R (outer ρ) (here ρ))) : States (fun ρ => ∀ x, R ρ x) :=
  ⟨_,.all a.text,fun ρ => forall_congr' fun x => a.exactAt (bind ρ x),
    fun ρ => Double.every (fun x => a.negativeAt (bind ρ x)) (h ρ)⟩

def use {R : Env V → Count → Prop} (a : Names f)
    (b : States (fun ρ => R (outer ρ) (here ρ))) : States (fun ρ => R ρ (f ρ)) :=
  (someValue (R := fun ρ x => f ρ = x ∧ R ρ x) (a.graph.both b)).byIff
    fun _ => ⟨fun ⟨_,e,k⟩ => e.symm ▸ k,fun k => ⟨_,rfl,k⟩⟩

def equation (a b : Expr V) : States (fun ρ => a.read ρ = b.read ρ) :=
  ⟨_,.eq a b,fun _ => Iff.rfl,fun _ => Iff.rfl⟩
end States

namespace Names
def rename (a : Names f) (σ : V → W) : Names (fun ρ => f (fun i => ρ (σ i))) :=
  ⟨a.graph.rename (Option.map σ)⟩

/-- Name an intermediate value once and bind it in a further calculation. -/
def letIn {F : Env V → Count → Count} (a : Names f)
    (b : Names (fun ρ => F (outer ρ) (here ρ))) :
    Names (fun ρ => F ρ (f ρ)) := by
  let swap : Option (Option V) → Option (Option V) := bind (bind (fun i =>
    some (some i)) none) (some none)
  constructor
  apply States.use (R := fun ρ x => F (outer ρ) x = here ρ) (a.rename some)
  exact b.graph.rename swap

def applyTo {F : Count → Count}
    (op : ∀ {U : Type} {u : Env U → Count}, Names u → Names (fun ρ => F (u ρ)))
    (a : Names f) : Names (fun ρ => F (f ρ)) :=
  letIn (F := fun _ => F) a (op ⟨States.equation (.var (some none)) (.var none)⟩)

def up (a : Names f) : Names (fun ρ => f (outer ρ)) := a.rename some

def atRole (i : V) : Names (fun ρ : Env V => ρ i) :=
  ⟨States.equation (.var (some i)) (.var none)⟩

def last : Names (here (V := V)) := atRole none

def same (a : Names f) (b : Names g) : States (fun ρ => f ρ = g ρ) :=
  States.use (R := fun ρ x => f ρ = x) b a.graph

def base : Names (fun _ : Env V => zero) :=
  ⟨States.equation .base (.var none)⟩

def more (a : Names f) : Names (fun ρ => next (f ρ)) :=
  ⟨States.use (R := fun ρ x => next x = here ρ) a.up
    (States.equation (.step (.var none)) (.var (some none)))⟩

def value (a : Count) : Names (fun _ : Env V => a) :=
  Attach.attach (P := fun a => Names (fun _ : Env V => a)) base (fun _ p => p.more) a

def add (a : Names f) (b : Names g) : Names (fun ρ => f ρ +ₙ g ρ) :=
  ⟨States.use (R := fun ρ x => x +ₙ g (outer ρ) = here ρ) a.up
    (States.use (R := fun ρ y => here ρ +ₙ y = here (outer ρ)) b.up.up
      (States.equation (.add (.var (some none)) (.var none)) (.var (some (some none)))))⟩

def mul (a : Names f) (b : Names g) : Names (fun ρ => f ρ *ₙ g ρ) :=
  ⟨States.use (R := fun ρ x => x *ₙ g (outer ρ) = here ρ) a.up
    (States.use (R := fun ρ y => here ρ *ₙ y = here (outer ρ)) b.up.up
      (States.equation (.mul (.var (some none)) (.var none)) (.var (some (some none)))))⟩

def le (a : Names f) (b : Names g) : States (fun ρ => f ρ ≤ₙ g ρ) :=
  States.someValue (R := fun ρ x => f ρ +ₙ x = g ρ) ((a.up.add last).same b.up)

def lt (a : Names f) (b : Names g) : States (fun ρ => f ρ <ₙ g ρ) :=
  a.more.le b
end Names

end ReasonProblem.Describe
