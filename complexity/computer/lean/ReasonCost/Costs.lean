import ReasonCost.Reader

namespace ReasonCost
open ReasonComputation

/-- Dispatch, including the outgoing edge, is one unit. -/
inductive Trace where
  | route
  | test
  | place
  | seq (a b : Trace)
  | fork (a b : Trace)

namespace Trace
def work : Trace → ℕ
  | route => 1
  | test => 2
  | place => 4
  | seq a b => work a + work b
  | fork a b => work a + work b + 2

def depth : Trace → ℕ
  | route => 1
  | test => 2
  | place => 4
  | seq a b => depth a + depth b
  | fork a b => max (depth a) (depth b) + 2

def created : Trace → ℕ
  | route | test => 0
  | place => 1
  | seq a b | fork a b => created a + created b

theorem bounds (t : Trace) : t.depth ≤ t.work ∧ 4*t.created ≤ t.work := by
  induction t <;> simp only [depth,work,created] <;> omega

end Trace

/-- One scan, successful or stopped. Each tally bit is part of the program.
The left fields consume two data bits per matched or mismatched available
letter. Missing letters cost one empty test each. -/
structure Counts where
  pages : ℕ
  left : ℕ
  right : ℕ
  missing : ℕ
  valid : missing ≤ left

namespace Counts
def program (c : Counts) := 13*c.pages + 3*(c.left+c.right)
def dataPops (c : Counts) := 2*(c.left-c.missing)
def pushes (c : Counts) := 2*c.right
def edits (c : Counts) := c.program + c.dataPops + c.pushes
def creations (c : Counts) := 7*c.edits

def charge (c : Counts) (hit : Bool) :=
  21 + 18*c.pages + 34*(c.program + c.dataPops) +
    32*c.pushes + 2*c.missing + if hit then 18 else 3

theorem limits (c : Counts) (hit : Bool) :
    7*c.program ≤ c.creations ∧ c.creations ≤ 14*c.program ∧
    34*c.program ≤ c.charge hit ∧ c.charge hit ≤ 39 + 68*c.program := by
  have := c.valid
  unfold charge creations edits dataPops pushes program
  split <;> omega

end Counts
end ReasonCost
