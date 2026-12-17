import ReasonProblem.Diagrams.TheFirstPowerSet

/-! Raising both entries preserves the strict order. The proof is a structural
induction in the calculus of finite derivations. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x y : Expr V}

def raisedOrder (x y : Expr V) : Claim V :=
  .imp (before x y) (before (successor x) (successor y))

theorem raisedAt (x : Expr V) (t : Expr (Option (Option V))) :
    toTwo (raisedOrder (up x) head) t = raisedOrder (two x) t := by
  let σ := place (fun i : V => shift (some i)) t
  change raisedOrder (replace σ (up x)) t = _
  rw [two_at]

def raisedPair (a : Expr V) (k : Strong h (raisedOrder x y)) :
    Strong h (raisedOrder x (.pair a y)) := by
  apply Proof.assumeThat
  have d := Proof.hypothesis (b := order) (m := true) h (before x (.pair a y))
  have e := advance d
  apply Proof.move (y := successor (successor y)) _ .same (.pair .same e.reverse)
  apply Proof.split (split_successor (Proof.move d .same e))
  · exact Proof.move (immediate (successor y)) (.pair .same (.reverse (.right .given))) .same
  exact previous (.applyTo ((k.extra _).extra _) (.right .given))

def raisedAll (x : Expr V) : Strong h (.any (raisedOrder (up x) head)) := by
  apply Proof.build _ rfl
  · exact .assumeThat (.contradiction (no_top (.right .given)))
  unfold stepPremise
  rw [raisedAt,raisedAt,raisedAt]
  exact raisedPair _ (.right (.right .given))

def raiseBoth (p : Strong h (before x y)) : Strong h (before (successor x) (successor y)) := by
  have k := Proof.specialize y (raisedAll (h := h) x)
  change Strong h (raisedOrder (replace (plug y) (up x)) y) at k
  rw [up_put] at k
  exact .applyTo k p

end FiniteProof

end ReasonProblem.Diagrams.Reflection
