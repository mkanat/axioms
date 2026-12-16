import ReasonProblem.Approximation.Arguments
import ReasonProblem.Signed.Points

/-! A proposed rate always yields a name. The rate condition
identifies what that name represents. The same construction accepts
any signed point program, preserving every value it already names. -/
namespace ReasonProblem.Measure.Repair
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open MeasureNotation BalanceNotation

theorem unchanged_name (x : Name) : correct x.program.code ≃ₘ x :=
  identical fun i => ((correct _).delivered i).symm.trans (agrees x i)

theorem unchanged_sequence (s : Sequence) (j : Count) :
    (sequence s.program.code).term j ≃ₘ s.term j :=
  identical fun i => (Name.delivered _ i).symm.trans (every_sequence s j i)

def signed (x y : Raw) : Balance := ⟨correct x,correct y⟩

theorem unchanged_signed (x : Balance) :
    signed x.credit.program.code x.debit.program.code ≃ₛ x :=
  Balance.component (unchanged_name _) (unchanged_name _)

def trial (s : Sequence) (r : Pattern) := correct (s.approximate r).code

theorem limit_value {s : Sequence} {r : Pattern} (h : s.CauchyAt r) :
    trial s r ≃ₘ Sequence.limit h := unchanged_name (Sequence.limit h)

theorem reaches {s : Sequence} {r : Pattern} (h : s.CauchyAt r) :
    s.ConvergesAt (trial s r) r := by
  intro i j e
  have a := Sequence.reaches h _ _ e
  exact ⟨Name.Le.chain a.1 (Name.Le.add (limit_value h).2 (Name.refl _)),
    (limit_value h).1.chain a.2⟩

theorem sufficient (s : Sequence) :
    (∃ r, s.CauchyAt r) ↔ ∃ r, s.ConvergesAt (trial s r) r :=
  ⟨fun ⟨r,h⟩ => ⟨r,reaches h⟩,fun ⟨_,h⟩ => ⟨_,h.cauchy⟩⟩

open Balance

def paired (p q : Code Two Report) : SignedSequence := ⟨sequence p,sequence q⟩

theorem unchanged_pair (s : SignedSequence) (j : Count) :
    (paired s.credits.program.code s.debits.program.code).term j ≃ₛ s.term j :=
  component (unchanged_sequence _ _) (unchanged_sequence _ _)

def signedTrial (s : SignedSequence) (r : Pattern) : Balance :=
  ⟨trial s.above r,trial s.below r⟩

theorem signed_limit {s : SignedSequence} {r : Pattern} (h : s.CauchyAt r) :
    signedTrial s r ≃ₛ SignedSequence.limit h :=
  component (limit_value h.above) (limit_value h.below)

theorem signed_reaches {s : SignedSequence} {r : Pattern} (h : s.CauchyAt r) :
    s.ConvergesAt (signedTrial s r) r :=
  fun _ _ e => (SignedSequence.no_loss h _ _ e).replace (Balance.same _) (signed_limit h)

theorem signed_sufficient (s : SignedSequence) :
    (∃ r, s.CauchyAt r) ↔ ∃ r, s.ConvergesAt (signedTrial s r) r :=
  ⟨fun ⟨r,h⟩ => ⟨r,signed_reaches h⟩,fun ⟨_,h⟩ => ⟨_,SignedSequence.cauchy h⟩⟩

def interpret (p : Raw) := signedTrial (Balance.sequence p) two_requests

theorem recovers_value {p : Raw} {x : Balance} (h : Balance.Fits p x) : interpret p ≃ₛ x :=
  (signed_limit (fits_cauchy h)).link (limit_eq h)

theorem signed_point (x : Balance) : interpret (approximate x).code ≃ₛ x :=
  recovers_value (Balance.fits x)

theorem can_name (p : Raw) : (∃ x, Balance.Fits p x) ↔ Balance.Fits p (interpret p) :=
  ⟨fun ⟨_,h⟩ n => (h n).replace (Balance.same _) (recovers_value h),
    fun h => ⟨_,h⟩⟩

end ReasonProblem.Measure.Repair
