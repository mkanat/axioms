import ReasonProblem.Diagrams.NamingTheEmptyRule

/-! The basic convention gives the empty pattern infinitely many names. A
different convention reserves exactly the blank for that pattern. Both name
every extensional rule, even though only the second can remove the empty
pattern. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

namespace Power

theorem tooMany : ¬∃ m, Presents Rule.fromText m AtLeastOne := by
  intro h
  obtain ⟨s,k⟩ := (emptyCriterion texts).mp h
  have w := (k (fork (fork s tip) tip)).mpr (Rule.self Rule.never)
  obtain ⟨a,b,e,g⟩ := w.occurs
  have n : Inside (fork (fork s tip) tip) s := by
    have j : Inside (fork (fork s tip) tip) (fork a b) := g.elim (Inside.left _) (Inside.right _)
    exact e.symm ▸ j
  have u : Inside (fork (fork s tip) tip) (fork s tip) := n.trans (.left _ (.here _))
  exact (Space.finite _).1 _ u

def choose (r : Rule) : Rule :=
  match r.compareAll Rule.never with
  | .isTrue _ => Rule.always
  | .isFalse _ => r

def unique : Sign → Rule
  | tip => Rule.never
  | fork _ v => choose (Rule.fromText v)

theorem available : Complete unique := by
  intro r
  cases r.compareAll Rule.never with
  | isTrue e => exact ⟨tip,e⟩
  | isFalse k =>
    refine ⟨fork tip r.text,?_⟩
    change r.Same (choose (Rule.fromText r.text))
    rw [Rule.retrieve]
    unfold choose
    cases r.compareAll Rule.never with
    | isTrue e => exact (k e).elim
    | isFalse => exact r.self

theorem oneEmpty : EmptyCodes unique (fork tip tip) := by
  intro u
  apply alone.trans
  cases u with
  | tip => exact ⟨fun _ => Rule.self _,fun _ => rfl⟩
  | fork a v =>
    refine ⟨fun e => (Raw.apart _ _ e.symm).elim,?_⟩
    change (choose (Rule.fromText v)).Same Rule.never → _
    unfold choose
    cases Rule.compareAll (Rule.fromText v) Rule.never with
    | isTrue => exact fun k => (Rule.absent tip ((k tip).mp (Rule.present tip))).elim
    | isFalse g => exact fun k => (g k).elim

theorem removal : Presents unique (except tip) AtLeastOne :=
  fromFinite available oneEmpty

end Power

end Patterns

end ReasonProblem.Diagrams.Reflection
