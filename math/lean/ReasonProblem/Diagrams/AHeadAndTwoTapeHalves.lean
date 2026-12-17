import ReasonProblem.Diagrams.NoPositiveProgram

/-! A deterministic tape machine with an explicit finite
transition table. Each half of the tape is a stack, with blanks continuing
indefinitely beyond its end. The head reads the first symbol of the right
half. Configurations may revisit earlier configurations. -/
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

inductive Direction where
  | left | stay | right

inductive Instruction where
  | yes | no
  | write (symbol : Sign) (move : Direction) (state : Sign)

inductive Table where
  | default (i : Instruction)
  | row (state symbol : Sign) (i : Instruction) (rest : Table)

def Table.lookup (q a : Sign) : Table → Instruction
  | .default i => i
  | .row s b i t =>
    if equalParts (fork (fork q a) (fork s b)) then i else t.lookup q a

structure Config where
  state : Sign
  left : Sign
  right : Sign

def head := part true
def tail := part false

inductive Event where
  | yes | no
  | advance (d : Config)

def act (l r : Sign) : Instruction → Event
  | .yes => .yes
  | .no => .no
  | .write a .right s => .advance ⟨s,fork a l,tail r⟩
  | .write a .left s => .advance ⟨s,tail l,fork (head l) (fork a (tail r))⟩
  | .write a .stay s => .advance ⟨s,l,fork a (tail r)⟩

def event (P : Table) (c : Config) :=
  act c.left c.right (P.lookup c.state (head c.right))

inductive Success (P : Table) : Config → Prop where
  | stop {c} : event P c = .yes → Success P c
  | next {c d} : event P c = .advance d → Success P d → Success P c

def blankBit := fork tip tip
def bracketBit := fork tip blankBit

def put : Sign → Sign → Sign
  | tip,u => fork blankBit u
  | fork a b,u => fork bracketBit (put a (put b u))

structure Device where
  start : Sign
  plan : Table

def Device.accepts (M : Device) (i j : Sign) :=
  Success M.plan ⟨M.start,tip,put (fork i j) tip⟩

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
