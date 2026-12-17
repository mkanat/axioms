import ReasonProblem.Diagrams.NumberCases

/-! An element of a finite ordinal is a finite ordinal. No set in this
interpretation can have omega as a member. Its power set would have to do so.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x y z : Expr V}

def boundedBy (x y : Expr V) :=
  Claim.imp (number y) (.imp (before x y) (number x))

def smallerPair (a : Expr V) (f : Strong h (boundedBy x y)) :
    Strong h (boundedBy x (.pair a y)) := by
  apply Proof.assumeThat
  apply Proof.assumeThat
  have n := Proof.hypothesis (b := order) (m := true) h (number (.pair a y))
  have k := Proof.hypothesis (b := order) (m := true) (.both h (number (.pair a y)))
    (before x (.pair a y))
  have e := advance k
  have r := lowerNumber ((n.extra _).asNumber e)
  apply Proof.split (split_successor (Proof.move k .same e))
  · exact Proof.asNumber (r.extra _) (.reverse (.right .given))
  exact (.applyTo ((((f.extra _).extra _).extra _).applyTo (r.extra _)) (.right .given))

theorem boundedAt (x : Expr V) (t : Expr (Option (Option V))) :
    toTwo (boundedBy (up x) head) t = boundedBy (two x) t := by
  change boundedBy (replace (place (fun i => shift (some i)) t) (up x)) t = _
  rw [two_at]

def smallerAll (x : Expr V) : Strong h (.any (boundedBy (up x) head)) := by
  apply Proof.build _ rfl
  · exact .assumeThat (.assumeThat (.contradiction (no_top (.right .given))))
  unfold stepPremise
  rw [boundedAt,boundedAt,boundedAt]
  exact smallerPair _ (.right (.right .given))

def smaller (n : Strong h (number y)) (d : Strong h (before x y)) : Strong h (number x) := by
  have u := Proof.specialize y (smallerAll (h := h) x)
  change Strong h (boundedBy (replace (plug y) (up x)) y) at u
  rw [up_put] at u
  exact (u.applyTo n).applyTo d

def allSmall (a : Strong h (domain y)) (d : Strong h (member x y)) :
    Strong h (number x) := by
  apply Proof.split a
  · exact smaller (.right .given) (numerical (.right .given) (d.extra _))
  exact old_number (Proof.asMember (d.extra _) .same (.right .given))

def no_container (a : Strong h (domain y)) (d : Strong h (member omega y)) : Strong h .ff :=
  apart_omega (allSmall a d) .same

def omegaSubset : Strong h (.any (.imp (domain head)
    (.imp (member head omega) (member head omega)))) :=
  .generalize (.assumeThat (.assumeThat (.right .given)))

def refute_power : Proves true (SetLanguage.deny SetLanguage.powerSet) := by
  apply Proof.assumeThat
  let c := Claim.both yes (translate SetLanguage.powerSet)
  have d : Strong c (translate SetLanguage.powerSet) := .right .given
  have k := (Proof.specialize omega d).applyTo omega_in
  apply Proof.useWitness k
  apply no_container (y := head) (.left (.right .given))
  exact .applyTo (.right (.applyTo (.specialize omega (.right (.right .given))) omega_in))
    omegaSubset

end FiniteProof

end ReasonProblem.Diagrams.Reflection
