import ReasonProblem.Diagrams.RewriteBook

/-! A fixed book of rules for classical two-sorted reasoning on signs.
Comprehension permits parameters and further quantifiers of both kinds. The
last rule records a conclusion at one literal input. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Build

def logic : Book :=
  (forTwo fun p q => .mark (proved (arrow p (arrow q p)))) +ᵇ
  (forThree fun p q r => .mark (proved (arrow (arrow p (arrow q r))
    (arrow (arrow p q) (arrow p r))))) +ᵇ
  (forTwo fun p q => .mark (proved (arrow p (arrow q (both p q))))) +ᵇ
  (forTwo fun p q => .mark (proved (arrow (both p q) p))) +ᵇ
  (forTwo fun p q => .mark (proved (arrow (both p q) q))) +ᵇ
  (forOne fun p => .mark (proved (arrow (no (no p)) p))) +ᵇ
  (forTwo fun p q => proved (arrow p q) ⟹ᵇ proved p ⟹ᵇ .mark (proved q))

def quantifiers : Book :=
  (forOne fun p => proved p ⟹ᵇ .mark (proved (allN p))) +ᵇ
  (forOne fun p => proved p ⟹ᵇ .mark (proved (allP p))) +ᵇ
  (forThree fun p t q => moved (give t) keep p q ⟹ᵇ
    .mark (proved (arrow (allN p) q))) +ᵇ
  (forThree fun p i q => moved keep (give i) p q ⟹ᵇ
    .mark (proved (arrow (allP p) q))) +ᵇ
  (forThree fun p s q => moved skip keep p s ⟹ᵇ
    .mark (proved (arrow (allN (arrow s q)) (arrow p (allN q))))) +ᵇ
  (forThree fun p s q => moved keep skip p s ⟹ᵇ
    .mark (proved (arrow (allP (arrow s q)) (arrow p (allP q)))))

def equations : Book :=
  (forOne fun t => .mark (proved (eqn t t))) +ᵇ
  (forFive fun p t u q r => moved (give t) keep p q ⟹ᵇ moved (give u) keep p r ⟹ᵇ
    .mark (proved (arrow (eqn t u) (arrow q r)))) +ᵇ
  (forTwo fun a b => .mark (proved (eqn (quote (put a b)) (combine (quote a) (quote b))))) +ᵇ
  (forTwo fun a b => .mark (proved (no (eqn (combine a b) (quote nil))))) +ᵇ
  (forFour fun a b x y => .mark (proved (arrow (eqn (combine a b) (combine x y))
    (both (eqn a x) (eqn b y)))))

def principles : Book :=
  (forOne fun i => .mark (proved (inductiveTest i))) +ᵇ
  (forTwo fun p q => moved keep skip p q ⟹ᵇ .mark (proved (comprehension q))) +ᵇ
  (forTwo fun x p => proved (arrow (eqn (letter nil) (quote x)) p) ⟹ᵇ .mark (goal x p))

def calculus := rewriteBook +ᵇ logic +ᵇ quantifiers +ᵇ equations +ᵇ principles

end Raw

end ReasonProblem.Diagrams.Reflection
