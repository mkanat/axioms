import ReasonProblem.Diagrams.DeepExtensionality

/-! The union witness is empty at empty, the predecessor at a successor, and
omega at omega. These lemmas handle the bound slots in the exact translation of
the Union axiom. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V W : Type}
def throughMember (t a : Expr V) :=
  Claim.ex (.both (domain head) (.both (member head (up a)) (member (up t) head)))

def united (u a : Expr V) :=
  Claim.any (.imp (domain head) (iffOf (member head (up u)) (throughMember head (up a))))

def hasUnion (a : Expr V) := Claim.ex (.both (domain head) (united head (up a)))

theorem sub_member (f : V → Expr W) (x y : Expr V) :
    sub f (member x y) = member (replace f x) (replace f y) := rfl

theorem sub_through (f : V → Expr W) (x y : Expr V) :
    sub f (throughMember x y) = throughMember (replace f x) (replace f y) := by
  change Claim.ex (.both (domain head)
    (.both (member head (replace (under f) (up y))) (member (replace (under f) (up x)) head))) = _
  rw [replace_up,replace_up]
  rfl

theorem sub_united (f : V → Expr W) (u a : Expr V) :
    sub f (united u a) = united (replace f u) (replace f a) := by
  change Claim.any (.imp (domain head) (iffOf (member head (replace (under f) (up u)))
    (sub (under f) (throughMember head (up a))))) = _
  rw [sub_through,replace_up,replace_up]
  rfl

theorem sub_hasUnion (f : V → Expr W) (a : Expr V) :
    sub f (hasUnion a) = hasUnion (replace f a) := by
  change Claim.ex (.both (domain head) (sub (under f) (united head (up a)))) = _
  rw [sub_united,replace_up]
  rfl

variable {h : Claim V} {x u a y t : Expr V}

def showsThrough (d : Strong h (domain x)) (k : Strong h (member x a))
    (e : Strong h (member t x)) : Strong h (throughMember t a) := by
  apply Proof.exhibit x
  change Strong h (.both (domain x) (.both (member x (replace (plug x) (up a)))
    (member (replace (plug x) (up t)) x)))
  rw [up_put,up_put]
  exact .both d (.both k e)

def showsUnion (d : Strong h (domain u)) (k : Strong h (united u a)) :
    Strong h (hasUnion a) := by
  apply Proof.exhibit u
  change Strong h (.both (domain u) (sub (plug u) (united head (up a))))
  rw [sub_united,up_put]
  exact .both d k

def transit (n : Strong h (number y)) (u : Strong h (member t x))
    (v : Strong h (member x y)) : Strong h (member t y) := by
  have p := numerical n v
  exact .first (compose (numerical (smaller n p) u) p)

def replaceUnion (k : Strong h (hasUnion x)) (e : Strong h (.eq x a)) :
    Strong h (hasUnion a) := by
  have p (t : Expr V) : put (hasUnion head) t = hasUnion t :=
    sub_hasUnion (plug t) head
  rw [← p a]
  apply Proof.rewriteAt _ e
  rw [p]
  exact k

end FiniteProof

end ReasonProblem.Diagrams.Reflection
