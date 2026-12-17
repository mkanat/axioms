import ReasonProblem.Diagrams.InspectionClosure

/-! Relate the evaluation table to the external spelling of a pattern in the
proof book. Assignments are matched at just the positions used in a particular
layout. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

variable {N V : Type} {ρ δ z : Obj U} {n : N → Sign} {f : N → K.Token}

def Covers (K : Carrier U) (ρ : Obj U) (n : N → Sign) (f : N → K.Token) :=
  ∀ i, pull ρ (K.literal (n i)) ≈ᵛ (f i).val

theorem coversMore (c : K.Covers ρ n f) (l : ρ ∈ᵛ K.names) (x : K.Token) :
    K.Covers (K.addN ρ x.val) (Ink.push n) (place f x) := by
  rintro (_|i)
  · exact K.head x.property ρ
  exact (tail l x.val K.blank (K.lit (n i))).trans (c i)

theorem patternValue (c : K.Covers ρ n f) (l : ρ ∈ᵛ K.names) (p : Pattern N) :
    K.val ρ (K.literal (p.write n)) ≈ᵛ (p.value K.alphabet f).val := by
  induction p with
  | var i => exact (valLetter l (K.lit (n i))).trans (c i)
  | lit s => exact valQuote l (K.lit s)
  | pair p q u v =>
    exact (valPair l (K.lit (p.write n)) (K.lit (q.write n))).trans (K.bracketEq u v)

def member (K : Carrier U) (z : Obj U) (t : K.Token) := t.val ∈ᵛ z

theorem markedBit (c : K.Covers ρ n f) (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows)
    (i : V) (v : V → Sign) (d : pull δ (K.literal (v i)) ≈ᵛ z) (p : Pattern N) :
    K.holds (K.literal ((Sentence.bit i p).write n v)) ρ δ ↔
      K.member z (p.value K.alphabet f) :=
  (holdsBit l r (K.lit (v i)) (K.lit (p.write n))).trans (memEq (patternValue c l p) d)

theorem closureFormula (c : K.Covers ρ n f) (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows)
    (i : V) (v : V → Sign) (d : pull δ (K.literal (v i)) ≈ᵛ z) (b : Rules N) :
    K.holds (K.literal ((b.say i).write n v)) ρ δ ↔ b.test K.alphabet (K.member z) f := by
  induction b generalizing ρ with
  | mark p => exact markedBit c l r i v d p
  | given p b ih =>
    exact (holdsArrow l r (K.lit ((Sentence.bit i p).write n v))
      (K.lit ((b.say i).write n v))).trans (imp_congr (markedBit c l r i v d p) (ih c l))
  | both a b u w =>
    exact (holdsBoth l r (K.lit ((a.say i).write n v)) (K.lit ((b.say i).write n v))).trans
      (and_congr (u c l) (w c l))
  | every b ih =>
    apply (holdsEach l r (K.lit ((b.say i).write (Ink.push n) v))).trans
    constructor
    · intro h x
      exact (ih (coversMore c l x) (bindIn l x.property)).mp (h x.val x.property)
    intro h x t
    exact (ih (coversMore c l ⟨x,t⟩) (bindIn l t)).mpr (h ⟨x,t⟩)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
