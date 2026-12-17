import ReasonProblem.Diagrams.LimitModel

/-! A reading of the proof book needs a collection of tokens, a blank, a
bracketing operation and a test for marks. The ambient universe need satisfy no
set axioms. The dependency on the stronger fragment is confined to obtaining a
reading in the limit. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

structure Reading (U : Universe) where
  pool : Obj U
  blank : Obj U
  marks : Obj U
  join : Obj U → Obj U → Obj U
  first : blank ∈ᵛ pool
  closed : ∀ {x y}, x ∈ᵛ pool → y ∈ᵛ pool → join x y ∈ᵛ pool
  respects : ∀ {x y u v}, x ≈ᵛ u → y ≈ᵛ v → join x y ≈ᵛ join u v

abbrev Graph := Formula (Triple Sign)

variable {U : Universe} {ρ : Sign → Obj U} {q : Graph}

def entry (q : Graph) (ρ : Sign → Obj U) (x y z : Obj U) :=
  Holds Equal Mem q (put3 ρ z y x)

theorem entryEq {x y z a b c : Obj U} (l : x ≈ᵛ a) (r : y ≈ᵛ b) (e : z ≈ᵛ c) :
    entry q ρ x y z ↔ entry q ρ a b c := by
  apply equivalent
  rintro (_|_|_|i)
  · exact e
  · exact r
  · exact l
  exact .refl _

namespace Reading
variable (K : Reading U)

abbrev Token := {x : Obj U // x ∈ᵛ K.pool}

def alphabet : Alphabet K.Token :=
  ⟨⟨K.blank,K.first⟩,fun x y => ⟨K.join x.val y.val,K.closed x.property y.property⟩⟩

def marked (x : K.Token) := x.val ∈ᵛ K.marks

def omits (b : Book) (t : Sign) :=
  Closed K.alphabet b K.marked ∧ ¬K.marked (K.alphabet.read t)

def graph (q : Graph) (ρ : Sign → Obj U) :=
  ∀ x y z, entry q ρ x y z ↔ z ≈ᵛ K.join x y

def fromCarrier [Fragment U] (L : Carrier U) (W : Obj U) : Reading U where
  pool := L.signs
  blank := Target.empty
  marks := W
  join := L.bracket
  first := L.blank
  closed := Carrier.joined
  respects := L.bracketEq

theorem graphFor [Fragment U] (L : Carrier U) (W : Obj U)
    (cover : ∀ x, ∃ i, ρ i ≈ᵛ x) : ∃ q : Graph, (fromCarrier L W).graph q ρ := by
  obtain ⟨p,t⟩ := L.bracketTerm (Term.here (base U)).old (Term.here (base U).more)
  let a := (base U).more.more.more.env
  let f := fun u : (base U).more.more.more.X => put3 ρ u.2 u.1.2 u.1.1.2
  have h : ∀ i, Occurs p i → Provide a f i := by
    rintro (_|_|_|x) _
    · exact ⟨none,fun _ => .refl _⟩
    · exact ⟨some none,fun _ => .refl _⟩
    · exact ⟨some (some none),fun _ => .refl _⟩
    obtain ⟨i,e⟩ := cover x
    exact ⟨some (some (some i)),fun _ => e.symm⟩
  obtain ⟨g,m⟩ := relabel p a f h
  exact ⟨g,fun x y z => (m ((((),x),y),z)).symm.trans (t _)⟩

end Reading

end Approximation

end ReasonProblem.Diagrams.Reflection
