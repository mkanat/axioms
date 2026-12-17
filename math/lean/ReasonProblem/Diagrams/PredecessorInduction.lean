import ReasonProblem.Diagrams.ConstantImage

/-! The bracket case of structural induction. Inspecting an incoming comparison
forces the left part to be the successor tag. The induction hypothesis on the
right part then suffices. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {a b x y z : Expr V} {m : Bool}

abbrev Strong (h p : Claim V) := Proof order true h p

def tag (k : Proof order m h (before x (.pair a b))) :
    Proof order m h (.eq a empty) := by
  apply Proof.split (Proof.inspect _ k)
  · apply Proof.useWitness (.right .given)
    exact .left (.unpair (.right (.unpair (.right .given))))
  apply Proof.useWitness (.right .given)
  apply Proof.useWitness (.right .given)
  exact .left (.unpair (.right (.unpair (.right (.right .given)))))

def advance (k : Proof order m h (before x (.pair a b))) :
    Proof order m h (.eq (.pair a b) (successor b)) := .pair (tag k) .same

def through (x y z : Expr V) := Claim.imp (before y z) (before x z)

def throughPair (d : Strong h (before x y)) (f : Strong h (through x y b))
    (a : Expr V) : Strong h (through x y (.pair a b)) := by
  apply Proof.assumeThat
  have u := Proof.hypothesis (b := order) (m := true) h (before y (.pair a b))
  have e := advance u
  apply Proof.move (y := successor b) _ .same e.reverse
  apply previous
  apply Proof.split (split_successor (Proof.move u .same e))
  · exact Proof.move ((d.extra _).extra _) .same (.right .given)
  exact ((f.extra _).extra _).applyTo (.right .given)

def two (x : Expr V) := up (up x)

theorem two_at (t : Expr (Option (Option V))) (x : Expr V) :
    replace (place (fun i => shift (some i)) t) (up x) = two x :=
  (combine shift (place (fun i => shift (some i)) t) x).trans (combine shift shift x).symm

theorem throughAt (x y : Expr V) (t : Expr (Option (Option V))) :
    toTwo (through (up x) (up y) head) t = through (two x) (two y) t := by
  let σ := place (fun i : V => shift (some i)) t
  change through (replace σ (up x)) (replace σ (up y)) t = _
  rw [two_at,two_at]

def composeAll (d : Strong h (before x y)) :
    Strong h (.any (through (up x) (up y) head)) := by
  apply Proof.build _ rfl
  · change Strong h (through (replace (plug blank) (up x)) (replace (plug blank) (up y)) blank)
    rw [up_put,up_put]
    exact .assumeThat (.contradiction (no_top (.right .given)))
  unfold stepPremise
  rw [throughAt,throughAt,throughAt]
  exact throughPair (.pass (.left .given) (d.lift.lift)) (.right (.right .given)) _

def compose (d : Strong h (before x y)) (k : Strong h (before y z)) : Strong h (before x z) := by
  have u := Proof.specialize z (composeAll d)
  change Strong h (through (replace (plug z) (up x)) (replace (plug z) (up y)) z) at u
  rw [up_put,up_put] at u
  exact u.applyTo k

def noLoopPair (k : Strong h (no (before b b))) (a : Expr V) :
    Strong h (no (before (.pair a b) (.pair a b))) := by
  apply Proof.assumeThat
  have v := Proof.hypothesis (b := order) (m := true) h (before (.pair a b) (.pair a b))
  have e := advance v
  have u := Proof.move (immediate b) .same e.reverse
  apply (k.extra _).applyTo
  apply Proof.split (split_successor (Proof.move v .same e))
  · exact Proof.move (u.extra _) .same (.right .given)
  exact compose (u.extra _) (.right .given)

def noLoops : Strong h (.any (no (before head head))) := by
  apply Proof.build _ rfl
  · exact .assumeThat (no_top (.right .given))
  exact noLoopPair (.right (.right .given)) _

def loop (k : Strong h (before x x)) : Strong h .ff :=
  (Proof.specialize x noLoops).applyTo k

def cycle (k : Strong h (before x y)) (d : Strong h (before y x)) : Strong h .ff :=
  loop (compose k d)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
