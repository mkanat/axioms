import ReasonProblem.Diagrams.WhatEventualDirectionsDecide

/-! Transport the eight clauses and the outcome
of any finite reader along agreement on every comparison. Agreement
is stated pointwise, without any equality principle for propositions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

def Match (r q : Row) := ∀ p x y, Weak r p x y ↔ Weak q p x y

namespace Match
variable {r q : Row}

theorem swap (h : Match r q) : Match q r := fun p x y => (h p x y).symm

theorem strict (h : Match r q) (p x y : Sign) : Strict r p x y ↔ Strict q p x y :=
  and_congr (h p x y) (not_congr (h p y x))

theorem separate (h : Match r q) {p v : Sign} (u : Distinguish s r p v) :
    Distinguish s q p v :=
  let ⟨x,y,l,t,k⟩ := u
  ⟨x,y,l,t,fun m => k ((h _ _ _).trans (m.trans (h _ _ _).symm))⟩

theorem laws (h : Match r q) (k : Lawful s r) : Lawful s q := by
  obtain ⟨dom,tot,con,tr,ag,sep,bal,st⟩ := k
  refine ⟨fun _ _ _ e => dom _ _ _ ((h _ _ _).mpr e),
    fun _ _ _ a => (tot _ _ _ a).imp (h _ _ _).mp (h _ _ _).mp,
    fun _ _ _ _ _ _ a b c => (h _ _ _).symm.trans ((con _ _ _ _ _ _ a b c).trans (h _ _ _)),
    fun _ _ _ _ i j l => (h _ _ _).mp (tr _ _ _ _ ((h _ _ _).mpr i) ((h _ _ _).mpr j) l),
    ?_,fun _ _ _ i j l m => h.separate (sep _ _ _ i j l m),?_,?_⟩
  · intro p v x y g i j t
    obtain ⟨l,m⟩ := ag p v x y g ((h _ _ _).mpr i) ((h _ _ _).mpr j) t
    exact ⟨(h _ _ _).mp l,fun k z => m (fun w => k ((h _ _ _).mp w)) ((h _ _ _).mpr z)⟩
  · intro x y
    exact ⟨fun i => (h _ _ _).mp ((bal x y).1 i),
      fun i j u => (bal x y).2 i (h.swap.separate j) ((h _ _ _).mpr u)⟩
  intro p x y i
  obtain ⟨t,l,m,v⟩ := st p x y ((h.strict _ _ _).mpr i)
  exact ⟨t,l,m,(h.strict _ _ _).mp v⟩

theorem reader (h : Match r q) (t : Tree) (v : Bool) :
    Tree.Gives r v t ↔ Tree.Gives q v t := by
  induction t with
  | out => exact Iff.rfl
  | ask _ _ _ _ _ i j =>
    exact or_congr (and_congr (h.strict _ _ _) i) (and_congr (h.strict _ _ _) j)

end Match

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
