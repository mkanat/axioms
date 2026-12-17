import ReasonProblem.Diagrams.AHeadAndTwoTapeHalves

/-! Prefix notation for an input on the tape. Uniqueness
holds even when the input is followed by more symbols. The two symbols
of this code are distinct from the unwritten tape. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

namespace Tape

theorem different : blankBit ≠ bracketBit :=
  fun e => Raw.apart _ _ (Raw.parts e).2

theorem firstInput {x y u v : Sign} (e : put x u = put y v) : x = y ∧ u = v := by
  induction x generalizing y u v with
  | tip =>
    cases y with
    | tip => exact ⟨rfl,(Raw.parts e).2⟩
    | fork => exact (different (Raw.parts e).1).elim
  | fork a b l r =>
    cases y with
    | tip => exact (different (Raw.parts e).1.symm).elim
    | fork c d =>
      obtain ⟨p,k⟩ := l (y := c) (u := put b u) (v := put d v) (Raw.parts e).2
      obtain ⟨q,w⟩ := r k
      exact ⟨congrArg₂ fork p q,w⟩

def prepare (todo written : Sign) := fork tip (fork todo written)
def task (x : Sign) := fork tip x
def state (c : Config) := fork (task c.state) (fork c.left c.right)
def again (u : Sign) := fork tip u
def failed := fork blankBit tip

def output : Event → Sign
  | .yes => tip
  | .no => failed
  | .advance c => again (state c)

def compare (x y l r : Text) := Text.branch .same (.build x y) l r
def nextText (x : Text) := Text.build (.constant tip) x
def pack (q l r : Text) := Text.build (nextText q) (.build l r)

def left := Text.take true (.take false .current)
def right := Text.take false (.take false .current)
def control := Text.take false (.take true .current)

theorem equalTip (u : Sign) : equalParts (fork u tip) = true ↔ u = tip := sameParts u tip

theorem differentTip (x y : Sign) : equalParts (fork (fork x y) tip) = false := by
  cases e : equalParts (fork (fork x y) tip)
  · rfl
  exact (Raw.apart _ _ ((equalTip _).mp e).symm).elim

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
