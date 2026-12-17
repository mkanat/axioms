import ReasonProblem.Diagrams.VisibleReadings

/-! A single formula can use parameters giving the bracket graph, and three
more places for the pool, blank and marks. A new binding shifts all earlier
positions equally. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

variable {U : Universe} {V : Type}

structure Places (V : Type) where
  pool : V
  blank : V
  marks : V
  parameters : Sign → V

def Places.more (L : Places V) : Places (Option V) :=
  ⟨some L.pool,some L.blank,some L.marks,raise L.parameters⟩

def front : Places (Triple Sign) :=
  ⟨some (some none),some none,none,fun i => some (some (some i))⟩

structure Matches (L : Places V) (s : V → Obj U) (K : Reading U) (ρ : Sign → Obj U) : Prop where
  pool : s L.pool = K.pool
  blank : s L.blank = K.blank
  marks : s L.marks = K.marks
  parameters : ∀ i, s (L.parameters i) = ρ i

variable {K : Reading U} {ρ : Sign → Obj U} {L : Places V} {s : V → Obj U}

theorem Matches.more (h : Matches L s K ρ) (x : Obj U) : Matches L.more (place s x) K ρ :=
  ⟨h.pool,h.blank,h.marks,h.parameters⟩

theorem matched (K : Reading U) (ρ : Sign → Obj U) :
    Matches front (put3 ρ K.marks K.blank K.pool) K ρ :=
  ⟨rfl,rfl,rfl,fun _ => rfl⟩

def link (q : Graph) (c : Sign → V) (x y z : V) := rename q (put3 c z y x)

theorem linked (q : Graph) {c : Sign → V} (t : ∀ i, s (c i) = ρ i) (x y z : V) :
    Holds Equal Mem (link q c x y z) s ↔ entry q ρ (s x) (s y) (s z) := by
  apply renamed
  rintro (_|_|_|i)
  · exact rfl
  · exact rfl
  · exact rfl
  exact t i

theorem Matches.linked {q : Graph} (h : Matches L s K ρ) (a : K.graph q ρ) (x y z : V) :
    Holds Equal Mem (link q L.parameters x y z) s ↔ s z ≈ᵛ K.join (s x) (s y) :=
  (Approximation.linked q h.parameters x y z).trans (a _ _ _)

end Approximation

end ReasonProblem.Diagrams.Reflection
