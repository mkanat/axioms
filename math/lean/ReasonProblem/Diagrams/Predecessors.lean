import ReasonProblem.Diagrams.ObjectSound

/-! Two ways to establish that one writing precedes another. In the first case
it is the immediate predecessor. In the second case we already have the
required comparison with that predecessor. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {permission : Bool}
def empty : Expr V := .pair blank blank
def successor (x : Expr V) : Expr V := .pair empty x
def omega : Expr V := blank

def order : Book :=
  .both (Raw.forOne fun x => .mark (.pair x (successor x)))
    (Raw.forTwo fun x y => .given (.pair x y) (.mark (.pair x (successor y))))

def before (x y : Expr V) : Claim V := .mark (.pair x y)

abbrev Show (h : Claim V) (p : Claim V) := Proof order false h p

namespace Proof
variable {b : Book} {m : Bool} {h p q r : Claim V} {x y : Expr V}

def extra (d : Proof b m h p) (q : Claim V) : Proof b m (.both h q) p :=
  .pass (.left .given) d

def hypothesis (h p : Claim V) : Proof b m (.both h p) p := .right .given
def sameMark (e : Proof b m h (.eq x y)) (k : Proof b m h (.mark x)) : Proof b m h (.mark y) :=
  .rewriteAt (.mark head) e k

def move {z u : Expr V} (k : Proof b m h (before x y))
    (d : Proof b m h (.eq x z)) (e : Proof b m h (.eq y u)) :
    Proof b m h (before z u) := sameMark (.pair d e) k

end Proof

theorem replace_up {W : Type} (σ : V → Expr W) (t : Expr V) :
    replace (under σ) (up t) = up (replace σ t) :=
  (combine shift (under σ) t).trans (combine σ shift t).symm

theorem twice_put (x y t : Expr V) :
    replace (plug y) (replace (under (plug x)) (up (up t))) = t := by
  rw [replace_up,up_put,up_put]

variable {h : Claim V} {x y : Expr V}

def immediate (x : Expr V) : Proof order permission h (before x (successor x)) := by
  apply Proof.finish
  apply Proof.first
  apply Proof.exhibit x
  change Proof order permission h (.eq
    (.pair (replace (plug x) (up x)) (successor (replace (plug x) (up x))))
    (.pair x (successor x)))
  rw [up_put]
  exact .same

def previous (d : Proof order permission h (before x y)) :
    Proof order permission h (before x (successor y)) := by
  apply Proof.finish
  apply Proof.second
  apply Proof.exhibit x
  apply Proof.exhibit y
  let f := fun t => replace (plug y) (replace (under (plug x)) (up (up t)))
  change Proof order permission h (.both (before (replace (plug y) (up x)) y)
    (.eq (.pair (f x) (successor (f y))) (.pair (replace (plug y) (up x)) (successor y))))
  unfold f
  rw [twice_put,twice_put,up_put]
  exact .both d .same

def split_successor (d : Proof order permission h (before x (successor y))) :
    Proof order permission h (.alt (.eq x y) (before x y)) := by
  apply Proof.split (Proof.inspect _ d)
  · apply Proof.useWitness (.right .given)
    exact .first (.trans (.left (.unpair (.right .given)))
      (.reverse (.right (.unpair (.right (.unpair (.right .given)))))))
  apply Proof.useWitness (.right .given)
  apply Proof.useWitness (.right .given)
  exact .second (Proof.move (.left (.right .given))
    (.reverse (.left (.unpair (.right (.right .given)))))
    (.reverse (.right (.unpair (.right (.unpair (.right (.right .given))))))))

def no_predecessor (d : Proof order permission h (before x empty)) :
    Proof order permission h .ff := by
  apply Proof.split (Proof.inspect _ d)
  · apply Proof.useWitness (.right .given)
    exact .apart (.left (.unpair (.right (.unpair (.right .given)))))
  apply Proof.useWitness (.right .given)
  apply Proof.useWitness (.right .given)
  exact .apart (.left (.unpair (.right (.unpair (.right (.right .given))))))

def no_top (d : Proof order permission h (before x omega)) :
    Proof order permission h .ff := by
  apply Proof.split (Proof.inspect _ d)
  · apply Proof.useWitness (.right .given)
    exact .apart (.right (.unpair (.right .given)))
  apply Proof.useWitness (.right .given)
  apply Proof.useWitness (.right .given)
  exact .apart (.right (.unpair (.right (.right .given))))

def before_step (x y : Expr V) :
    Proof order permission h (iffOf (before x (successor y)) (.alt (.eq x y) (before x y))) := by
  apply Proof.both
  · exact .assumeThat (split_successor (.right .given))
  apply Proof.assumeThat
  apply Proof.split (.right .given)
  · exact Proof.move (immediate y) (.reverse (.right .given)) .same
  exact previous (.right .given)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
