import ReasonProblem.Diagrams.ReadingCondition

/-! A formula with one extra slot states the value of a literal or a pattern.
The bracket construction binds two intermediate values and tests just one graph
entry. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

variable {U : Universe} {V N : Type}

def Produces (a : Formula (Option V)) (s : V → Obj U) (x : Obj U) :=
  ∀ z, Holds Equal Mem a (place s z) ↔ z ≈ᵛ x

def putAt (a : Formula (Option V)) (j : Triple V) : Formula (Triple V) :=
  rename a (place (fun i => some (some (some i))) j)

def pairAt (L : Places V) (q : Graph) (a b : Formula (Option V)) : Formula (Option V) :=
  .ex (.ex (.and (putAt a (some none)) (.and (putAt b none)
    (link q L.more.more.more.parameters (some none) none (some (some none))))))

variable {K : Reading U} {ρ : Sign → Obj U} {L : Places V} {s : V → Obj U}
  {q : Graph} {x y : Obj U} {a b : Formula (Option V)}

theorem Produces.atSlot (k : Produces a s x) (i j z : Obj U) (v : Triple V) :
    Holds Equal Mem (putAt a v) (put3 s j i z) ↔ put3 s j i z v ≈ᵛ x := by
  apply (renamed _ _ a _ _ _ _).trans (k _)
  rintro (_|u) <;> rfl

theorem Produces.pair (h : Matches L s K ρ) (g : K.graph q ρ)
    (l : Produces a s x) (r : Produces b s y) :
    Produces (pairAt L q a b) s (K.join x y) := by
  intro z
  constructor
  · rintro ⟨u,v,k,t,m⟩
    have d := (l.atSlot u v z (some none)).mp k
    have e := (r.atSlot u v z none).mp t
    have f := (((h.more z).more u).more v).linked g (some none) none (some (some none))
    exact (f.mp m).trans (K.respects d e)
  intro t
  exact ⟨x,y,(l.atSlot x y z (some none)).mpr (.refl _),(r.atSlot x y z none).mpr (.refl _),
    ((((h.more z).more x).more y).linked g (some none) none (some (some none))).mpr t⟩

def literal (L : Places V) (q : Graph) : Sign → Formula (Option V)
  | tip => .equal none (some L.blank)
  | fork i j => pairAt L q (literal L q i) (literal L q j)

def pattern (L : Places V) (q : Graph) (f : N → V) : Pattern N → Formula (Option V)
  | .var i => .equal none (some (f i))
  | .lit t => literal L q t
  | .pair a b => pairAt L q (pattern L q f a) (pattern L q f b)

theorem literalAt (h : Matches L s K ρ) (g : K.graph q ρ) (t : Sign) :
    Produces (literal L q t) s (K.alphabet.read t).val := by
  induction t with
  | tip =>
    intro z
    change z ≈ᵛ s L.blank ↔ z ≈ᵛ K.blank
    rw [h.blank]
  | fork _ _ l r => exact Produces.pair h g l r

theorem patternAt (h : Matches L s K ρ) (g : K.graph q ρ)
    {f : N → V} {v : N → K.Token} (k : ∀ i, s (f i) = (v i).val) (p : Pattern N) :
    Produces (pattern L q f p) s (p.value K.alphabet v).val := by
  induction p with
  | var i =>
    intro z
    change z ≈ᵛ s (f i) ↔ z ≈ᵛ (v i).val
    rw [k i]
  | lit t => exact literalAt h g t
  | pair _ _ l r => exact Produces.pair h g l r

end Approximation

end ReasonProblem.Diagrams.Reflection
