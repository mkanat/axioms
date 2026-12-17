import ReasonProblem.Diagrams.Predecessors

/-! A numerical name starts at empty and continues by the single bracketing
instruction. The spare blank names their whole collection. These three
definitions are formulas of the object calculus. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {permission : Bool}

def number (x : Expr V) : Claim V := .alt (.eq x empty) (before empty x)
def domain (x : Expr V) : Claim V := .alt (number x) (.eq x omega)
def member (x y : Expr V) : Claim V :=
  .alt (before x y) (.both (.eq y omega) (number x))

variable {h : Claim V} {x y : Expr V}

def zero_number : Proof order permission h (number empty) := .first .same
def zero_in : Proof order permission h (domain empty) := .first zero_number
def omega_in : Proof order permission h (domain omega) := .second .same

def next_number (a : Proof order permission h (number x)) :
    Proof order permission h (number (successor x)) := by
  apply Proof.second
  apply Proof.split a
  · exact Proof.move (immediate x) (.right .given) .same
  exact previous (.right .given)

def next_in (a : Proof order permission h (number x)) :
    Proof order permission h (domain (successor x)) :=
  .first (next_number a)

def in_omega (a : Proof order permission h (number x)) :
    Proof order permission h (member x omega) :=
  .second (.both .same a)

def old_number (a : Proof order permission h (member x omega)) :
    Proof order permission h (number x) := by
  apply Proof.split a
  · exact .contradiction (no_top (.right .given))
  exact .right (.right .given)

def apart_omega (a : Proof order permission h (number x)) (k : Proof order permission h (.eq x omega)) :
    Proof order permission h .ff := by
  apply Proof.split a
  · exact .apart (.trans (.reverse (k.extra _)) (.right .given))
  exact no_top (Proof.move (.right .given) .same (k.extra _))

def empty_set (a : Proof order permission h (member x empty)) :
    Proof order permission h .ff := by
  apply Proof.split a
  · exact no_predecessor (.right .given)
  exact .apart (.reverse (.left (.right .given)))

def numerical (k : Proof order permission h (number y)) (a : Proof order permission h (member x y)) :
    Proof order permission h (before x y) := by
  apply Proof.split a
  · exact .right .given
  exact .contradiction (apart_omega (k.extra _) (.left (.right .given)))

def in_next (x : Expr V) : Proof order permission h (member x (successor x)) := .first (immediate _)

def succession (n : Proof order permission h (number x)) (y : Expr V) :
    Proof order permission h (iffOf (member y (successor x)) (.alt (member y x) (.eq y x))) := by
  apply Proof.both
  · apply Proof.assumeThat
    apply Proof.split (split_successor (numerical ((next_number n).extra _) (.right .given)))
    · exact .second (.right .given)
    exact .first (.first (.right .given))
  apply Proof.assumeThat
  apply Proof.split (.right .given)
  · exact .first (previous (numerical ((n.extra _).extra _) (.right .given)))
  exact .first (Proof.move (immediate x) (.reverse (.right .given)) .same)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
