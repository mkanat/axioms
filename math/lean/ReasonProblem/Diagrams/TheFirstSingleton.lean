import ReasonProblem.Diagrams.MembershipDeductions

/-! The first singleton from different premises, as deductions in the pure
language. None of these rules declares the premises true. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof
open Coding FiniteProof Target

open SetLanguage
variable {V : Type} {h : Formula V} {e x : V}

def single (x e : V) : Formula V :=
  .all (equiv (.member none (some x)) (.equal none (some e)))

def hasOne (e : V) : Formula V := .ex (single none (some e))

def firstTwo : Formula Empty := .ex (.and (emptyAt none) (hasOne none))

def fromPair (d : Deduction h (paired x e e)) : Deduction h (single x e) := by
  apply Deduction.general
  have k := Deduction.specialize none (Deduction.more d)
  apply Deduction.both
  · apply Deduction.assumeThat
    exact .casesOf (.applyTo ((k.left).extra _) (.right .given)) (.right .given) (.right .given)
  exact .assumeThat (.applyTo ((k.right).extra _) (.introL (.right .given)))

def allSingles :
    Deduction SetLanguage.pairing (.all (hasOne none)) := by
  apply Deduction.general
  have d : Deduction (older SetLanguage.pairing) _ :=
    Deduction.specialize none (Deduction.specialize none .given)
  apply Deduction.useOne d
  apply Deduction.exhibit none
  exact fromPair (.right .given)

def fromStep (a : Deduction h (emptyAt e)) (d : Deduction h (after x e)) :
    Deduction h (single x e) := by
  apply Deduction.general
  have k := Deduction.specialize none (Deduction.more d)
  have n := Deduction.specialize none (Deduction.more a)
  apply Deduction.both
  · apply Deduction.assumeThat
    apply Deduction.casesOf (.applyTo ((k.left).extra _) (.right .given))
    · exact .absurd (.applyTo ((n.extra _).extra _) (.right .given))
    exact .right .given
  exact .assumeThat (.applyTo ((k.right).extra _) (.introR (.right .given)))

def inRow {w : V} (d : Deduction h (inductiveSet w)) :
    Deduction h (.ex (.and (emptyAt none) (hasOne none))) := by
  apply Deduction.useOne d.left
  apply Deduction.exhibit none
  apply Deduction.both (.right (.right .given))
  have m := Deduction.specialize none (Deduction.more d.right)
  apply Deduction.useOne (.applyTo (m.extra _) (.left (.right .given)))
  apply Deduction.exhibit none
  exact fromStep (.right (.right (.left .given))) (.right (.right .given))

def fromInfinity : Deduction SetLanguage.infinity firstTwo := by
  apply Deduction.useOne .given
  exact inRow (.right .given)

def byExtension (x e : V) : Formula V :=
  .imp (.all (equiv (.member none (some x)) (.member none (some e)))) (.equal x e)

def small (d : Deduction h (emptyAt e)) (s : Deduction h (subset x e))
    (k : Deduction h (byExtension x e)) : Deduction h (.equal x e) := by
  apply Deduction.applyTo k
  apply Deduction.general
  apply Deduction.both (Deduction.specialize none (Deduction.more s))
  apply Deduction.assumeThat
  exact .absurd (.applyTo ((Deduction.specialize none (Deduction.more d)).extra _) (.right .given))

def byPower (d : Deduction h (emptyAt e)) (p : Deduction h (powerOf x e))
    (k : Deduction (older h) (byExtension none (some e))) : Deduction h (single x e) := by
  apply Deduction.general
  have t := Deduction.specialize none (Deduction.more p)
  apply Deduction.both
  · apply Deduction.assumeThat
    exact small (Deduction.extra (Deduction.more d) _)
      (.applyTo (t.left.extra _) (.right .given)) (k.extra _)
  apply Deduction.assumeThat
  apply Deduction.applyTo (t.right.extra _)
  apply Deduction.general
  apply Deduction.assumeThat
  exact .changeRight (.right (.left .given)) (.right .given)

def applyExt (x y : V) (d : Deduction h (.all (.all (byExtension (some none) none)))) :
    Deduction h (byExtension x y) :=
  .specialize y (.specialize x d)

def fromPower :
    Deduction (.and SetLanguage.extensionality powerSet)
      (.all (.imp (emptyAt none) (hasOne none))) := by
  apply Deduction.general
  apply Deduction.assumeThat
  apply Deduction.useOne (.specialize none (.right (.left .given)))
  apply Deduction.exhibit none
  apply byPower (.right (.left .given)) (.right .given)
  exact applyExt none (some (some none)) (.left (.left (.left .given)))

def different (d : Deduction h (emptyAt e)) (s : Deduction h (single x e)) :
    Deduction h (deny (.equal x e)) := by
  have m := Deduction.applyTo (Deduction.specialize e s).right .same
  apply Deduction.assumeThat
  exact .applyTo ((Deduction.specialize e d).extra _) (.changeRight (.right .given) (m.extra _))

end SetProof

end ReasonProblem.Diagrams.Reflection
