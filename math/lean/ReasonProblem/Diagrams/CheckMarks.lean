import ReasonProblem.Diagrams.ReadSigns

/-! Give the intended meaning of each of the six kinds of mark. A substitution
is described by the pairs of assignments it relates. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

def move {X : Type} (read : (Sign → X) → Sign → X) :
    Sign → (Sign → X) → (Sign → X) → Prop
  | .tip,ρ,σ => ρ = σ
  | .fork .tip _,ρ,σ => ∃ x, ρ = add σ x
  | .fork (.fork .tip .tip) t,ρ,σ => σ = add ρ (read ρ t)
  | .fork _ s,ρ,σ => ∃ a b x, ρ = add a x ∧ σ = add b x ∧ move read s a b

abbrev Ns := move val
abbrev Ps := move (fun (δ : Rows) i => δ i)

def lookupN (s i t : Sign) := ∀ ρ σ, Ns s ρ σ → σ i = val ρ t
def lookupP (s i j : Sign) := ∀ δ ε, Ps s δ ε → ε i = δ j
def maps (s t u : Sign) := ∀ ρ σ, Ns s ρ σ → val σ t = val ρ u
def moves (s z p q : Sign) :=
  ∀ ρ σ δ ε, Ns s ρ σ → Ps z δ ε → (holds p σ ε ↔ holds q ρ δ)

def verifies : Sign → Prop
  | .fork Ink.goal (.fork x p) => ∀ ρ δ, holds p (add ρ x) δ
  | .fork InkTags.nlookup (.fork s (.fork i t)) => lookupN s i t
  | .fork InkTags.plookup (.fork s (.fork i j)) => lookupP s i j
  | .fork InkTags.mapped (.fork s (.fork a b)) => maps s a b
  | .fork InkTags.moved (.fork s (.fork z (.fork a b))) => moves s z a b
  | .fork InkTags.proved p => valid p
  | _ => False

theorem valid_iff (p : Sign) : verifies (proved p) ↔ valid p := Iff.rfl

theorem marked_iff (x p : Sign) :
    verifies (goal x p) ↔ ∀ ρ δ, holds p (add ρ x) δ := Iff.rfl

theorem moved_iff (s z p q : Sign) :
    verifies (moved s z p q) ↔ moves s z p q := Iff.rfl

end Raw

end ReasonProblem.Diagrams.Reflection
