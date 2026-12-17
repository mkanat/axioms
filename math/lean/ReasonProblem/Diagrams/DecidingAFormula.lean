import ReasonProblem.Diagrams.TheTwoAnswers

/-! Deduce a case split for an arbitrary formula from the two-input principle,
Extensionality, Empty Set, Pairing and the one Separation instance with the
relevant parameters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h p : Formula V} {a u v z w : V}

structure Given (h p : Formula V) where
  ext : Deduction h (liftClosed SetLanguage.extensionality)
  pair : Deduction h (liftClosed SetLanguage.pairing)
  select : Deduction h (liftClosed forTwo)
  separate : Deduction h (demand p)

def Given.more (G : Given h p) (q : Formula (Option V)) :
    Given (.and (older h) q) (older p) where
  ext := closedMore G.ext _
  pair := closedMore G.pair _
  select := closedMore G.select _
  separate := by
    have d := carry G.separate q
    unfold older at d
    rw [demandRename] at d
    exact d

def subsets (G : Given h p) (n : Deduction h (deny (.equal z w)))
    (m : Deduction h (paired a z w))
    (d : Deduction h (side p u a z)) (k : Deduction h (side p v a w)) :
    Deduction h (splitOn p) :=
  compareSets G.ext n d k (specializeTwo G.select
    (nonemptySide d (pairLeft m)) (nonemptySide k (pairRight m)))

def oneSubset (G : Given h p) (n : Deduction h (deny (.equal z w)))
    (m : Deduction h (paired a z w)) (d : Deduction h (side p u a z)) :
    Deduction h (splitOn p) := by
  apply Deduction.useOne (cutAt a w G.separate)
  exact subsets (G.more _) (carry n _) (carry m _) (addSide d _) (.right .given)

def onPair (G : Given h p) (n : Deduction h (deny (.equal z w)))
    (m : Deduction h (paired a z w)) : Deduction h (splitOn p) := by
  apply Deduction.useOne (cutAt a z G.separate)
  exact oneSubset (G.more _) (carry n _) (carry m _) (.right .given)

def onDifferent (G : Given h p) (n : Deduction h (deny (.equal z w))) :
    Deduction h (splitOn p) := by
  apply Deduction.useOne (makePair z w G.pair)
  exact onPair (G.more _) (carry n _) (.right .given)

def onSingleton (G : Given h p) (e : Deduction h (emptyAt z)) (s : Deduction h (hasOne z)) :
    Deduction h (splitOn p) := by
  apply Deduction.useOne s
  exact onDifferent (G.more _) (different (carry e _) (.right .given))

def decideWith (G : Given h p) (a : Deduction h (liftClosed firstTwo)) :
    Deduction h (splitOn p) := by
  apply Deduction.useOne a
  exact onSingleton (G.more _) (.left (.right .given)) (.right (.right .given))

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
