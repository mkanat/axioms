import ReasonProblem.Diagrams.SlotRules

/-! The rules checking substitution into a formula. A substitution for a sign
letter can be an arbitrary term. A predicate letter can be replaced by another
letter. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

end ReasonProblem.Diagrams.Reflection

namespace MembershipSyntax
scoped infixr:43 " +ᵇ " => ReasonProblem.Diagrams.Reflection.Rules.both
scoped infixr:45 " ⟹ᵇ " => ReasonProblem.Diagrams.Reflection.Rules.given
end MembershipSyntax

namespace ReasonProblem.Diagrams.Reflection
namespace Raw
open Build MembershipSyntax

def readSign : Book :=
  (forOne fun i => .mark (nlookup keep i (letter i))) +ᵇ
  (forOne fun i => .mark (nlookup skip i (letter (after i)))) +ᵇ
  (forOne fun t => .mark (nlookup (give t) nil t)) +ᵇ
  (forTwo fun t i => .mark (nlookup (give t) (after i) (letter i))) +ᵇ
  (forOne fun s => .mark (nlookup (lift s) nil (letter nil))) +ᵇ
  (forFour fun s i t u => nlookup s i t ⟹ᵇ mapped skip t u ⟹ᵇ
    .mark (nlookup (lift s) (after i) u))

def readPredicate : Book :=
  (forOne fun i => .mark (plookup keep i i)) +ᵇ
  (forOne fun i => .mark (plookup skip i (after i))) +ᵇ
  (forOne fun j => .mark (plookup (give j) nil j)) +ᵇ
  (forTwo fun j i => .mark (plookup (give j) (after i) i)) +ᵇ
  (forOne fun s => .mark (plookup (lift s) nil nil)) +ᵇ
  (forThree fun s i j => plookup s i j ⟹ᵇ .mark (plookup (lift s) (after i) (after j)))

def writeTerm : Book :=
  (forThree fun s i t => nlookup s i t ⟹ᵇ .mark (mapped s (letter i) t)) +ᵇ
  (forTwo fun s x => .mark (mapped s (quote x) (quote x))) +ᵇ
  (forFive fun s a b x y => mapped s a x ⟹ᵇ mapped s b y ⟹ᵇ
    .mark (mapped s (combine a b) (combine x y)))

def writeAtom : Book :=
  (forTwo fun s z => .mark (moved s z nil nil)) +ᵇ
  (forSix fun s z a b x y => mapped s a x ⟹ᵇ mapped s b y ⟹ᵇ
    .mark (moved s z (eqn a b) (eqn x y))) +ᵇ
  (forSix fun s z i j a b => plookup z i j ⟹ᵇ mapped s a b ⟹ᵇ
    .mark (moved s z (bit i a) (bit j b)))

def writeFormula : Book :=
  (forSix fun s z a b p q => moved s z a p ⟹ᵇ moved s z b q ⟹ᵇ
    .mark (moved s z (both a b) (both p q))) +ᵇ
  (forSix fun s z a b p q => moved s z a p ⟹ᵇ moved s z b q ⟹ᵇ
    .mark (moved s z (arrow a b) (arrow p q))) +ᵇ
  (forFour fun s z p q => moved (lift s) z p q ⟹ᵇ
    .mark (moved s z (allN p) (allN q))) +ᵇ
  (forFour fun s z p q => moved s (lift z) p q ⟹ᵇ
    .mark (moved s z (allP p) (allP q)))

def rewriteBook : Book := readSign +ᵇ readPredicate +ᵇ writeTerm +ᵇ writeAtom +ᵇ writeFormula

end Raw

end ReasonProblem.Diagrams.Reflection
