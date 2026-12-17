import ReasonProblem.Diagrams.ReadingPremises

/-! The input comprises a source, a requested conclusion, and two finite
writings. One writing states each premise, and the other gives the deduction.
The Boolean test is both necessary and sufficient for the specified calculus.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

def proofFrom (F : Statement → Prop) (p : Statement) :=
  ∃ h, Part F h ∧ Nonempty (Deduction h p)

def acceptsFrom (r : Source) (p : Statement) : Sign → Bool
  | tip => false
  | fork list t =>
    match premises r list with
    | none => false
    | some h => accepts .nil h p t

def check (r : Source) (target w : Sign) : Bool :=
  match parse .nil target with
  | none => false
  | some p => acceptsFrom r p w

def closed (p : Statement) := text .nil p

theorem reads (p : Statement) (r : Source) (w : Sign) :
    check r (closed p) w = acceptsFrom r p w := by
  unfold check closed
  rw [parsed]

variable {r : Source} {F : Statement → Prop} {p : Statement} {w : Sign}

theorem accepted (h : Supplies r F) (k : acceptsFrom r p w = true) : proofFrom F p := by
  cases w with
  | tip => exact (Bool.false_ne_true k).elim
  | fork a b =>
    rw [acceptsFrom] at k
    cases e : premises r a with
    | none =>
      rw [e] at k
      exact (Bool.false_ne_true k).elim
    | some g =>
      rw [e] at k
      exact ⟨g,permitted h a e,(exactCheck .nil _ _).mp ⟨b,k⟩⟩

theorem anyTarget {u : Sign} (h : Supplies r F) (k : check r u w = true) :
    ∃ p, parse .nil u = some p ∧ proofFrom F p := by
  unfold check at k
  cases e : parse .nil u with
  | none =>
    rw [e] at k
    exact (Bool.false_ne_true k).elim
  | some p =>
    rw [e] at k
    exact ⟨p,rfl,accepted h k⟩

theorem verifies (g : Supplies r F) (p : Statement) :
    (∃ w, check r (closed p) w = true) ↔ proofFrom F p := by
  constructor
  · rintro ⟨w,h⟩
    rw [reads] at h
    exact accepted g h
  rintro ⟨h,l,⟨d⟩⟩
  obtain ⟨i,k⟩ := (premisesExact g h).mpr l
  refine ⟨fork i (write d (notationAt .nil)),?_⟩
  rw [reads,acceptsFrom,k]
  exact written .nil d

theorem verifiesZFC (p : Statement) :
    (∃ w, check classical (closed p) w = true) ↔ proofFrom assumptions p :=
  verifies allClassical p

theorem withoutCases (p : Statement) :
    (∃ w, check axioms (closed p) w = true) ↔ proofFrom ZFC p :=
  verifies allZFC p

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
