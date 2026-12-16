import ReasonProblem.Rules.Arguments

/-! Use the existing numeral code for two slots to write each
instruction and each finite datum. Only a depth bound controls the
interpreter. It never needs to judge whether an arbitrary input is typed. -/
namespace ReasonProblem.Simulate
open Current Selection Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Tag
def take := zero
def base := next take
def step := next base
def skip := next step
def thenDo := next skip
def pair := next thenDo
def left := next pair
def right := next left
def first := next right
def second := next first
def branch := next second
def keep := next branch
def fill := next keep
def repeatOn := next fill
end Tag

def literal := Attach.iterate (key Tag.base zero) (key Tag.step)

def triple (a b c : Count) := key a (key b c)

def write : {s t : Kind} → Code s t → Count
  | _,_, .use => key Tag.take zero
  | _,_, .base => key Tag.base zero
  | _,_, .step p => key Tag.step (write p)
  | _,_, .skip => key Tag.skip zero
  | _,_, .thenDo p q => key Tag.thenDo (key (write p) (write q))
  | _,_, .pair p q => key Tag.pair (key (write p) (write q))
  | _,_, .left => key Tag.left zero
  | _,_, .right => key Tag.right zero
  | _,_, .first p => key Tag.first (write p)
  | _,_, .second p => key Tag.second (write p)
  | _,_, .branch p q r => key Tag.branch (triple (write p) (write q) (write r))
  | _,_, .keep p => key Tag.keep (write p)
  | _,_, .fill p q => key Tag.fill (key (write p) (write q))
  | _,_, .repeatOn p q r => key Tag.repeatOn (triple (write p) (write q) (write r))

theorem write_literal (s : Kind) : ∀ n, write (s := s) (.atValue n) = literal n :=
  Attach.every (fun n => write (s := s) (.atValue n) = literal n) rfl
    (fun _ e => congrArg (key Tag.step) e)

def data : {s : Kind} → Data s → Count
  | _,.unit => zero
  | _,.num n => n
  | _,.both a b => key (data a) (data b)
  | _,.first a => front false (data a)
  | _,.second a => front true (data a)
  | _,.kept p x => key (write p) (data x)

end ReasonProblem.Simulate
