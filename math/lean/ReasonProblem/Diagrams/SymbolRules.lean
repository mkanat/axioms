import ReasonProblem.Diagrams.Inspection

/-! The same constructors write actual marks and the patterns in a rule. Letter
positions have two separate stacks, one for signs and one for predicate
letters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

class Build (T : Type) where
  nil : T
  put : T → T → T

instance : Build Sign := ⟨tip,fork⟩
instance {V : Type} : Build (Pattern V) := ⟨.lit tip,.pair⟩

namespace InkTags
open Ink

@[match_pattern] def nlookup := more goal
@[match_pattern] def plookup := more nlookup
@[match_pattern] def mapped := more plookup
@[match_pattern] def moved := more mapped
@[match_pattern] def proved := more moved

end InkTags

open Build
variable {T : Type} [Build T]

def spell : Sign → T
  | .tip => nil
  | .fork a b => put (spell a) (spell b)

def tag (s : Sign) (t : T) := put (spell s) t
def after (i : T) := put nil i
def letter (i : T) := tag Ink.name i
def quote (t : T) := tag Ink.literal t
def combine (u v : T) := tag Ink.pair (put u v)
def eqn (u v : T) := tag Ink.same (put u v)
def bit (i t : T) := tag Ink.asks (put i t)
def both (p q : T) := tag Ink.both (put p q)
def iffOf (p q : T) := both (tag Ink.arrow (put p q)) (tag Ink.arrow (put q p))
def arrow (p q : T) := tag Ink.arrow (put p q)
def no (p : T) := arrow p nil
def allN (p : T) := tag Ink.each p
def allP (p : T) := tag Ink.every p
def goal (x p : T) := tag Ink.goal (put x p)

/- Codes for identity, removing a slot, supplying its value and passing a binder. -/
def keep : T := nil
def skip : T := after nil
def give (t : T) := put (after nil) t
def lift (s : T) := put (after (after nil)) s

/- Kinds of line in the inference rules. -/
def nlookup (s i t : T) := tag InkTags.nlookup (put s (put i t))
def plookup (s i j : T) := tag InkTags.plookup (put s (put i j))
def mapped (s u v : T) := tag InkTags.mapped (put s (put u v))
def moved (s z p q : T) := tag InkTags.moved (put s (put z (put p q)))
def proved (p : T) := tag InkTags.proved p

def inductiveTest (i : T) :=
  arrow (bit i (quote nil))
    (arrow (allN (allN (arrow (bit i (letter (after nil)))
      (arrow (bit i (letter nil)) (bit i (combine (letter (after nil)) (letter nil)))))))
      (allN (bit i (letter nil))))

def comprehension (p : T) := no (allP (no (allN (iffOf (bit nil (letter nil)) p))))

end Raw

end ReasonProblem.Diagrams.Reflection
