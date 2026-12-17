import ReasonProblem.Diagrams.WhatCanChangeAnAnswer

/-! Pair each actual revision with a newly proved question.
The resulting writing has the same number of entries as the revisions,
has no repeats, and is contained in the original list of questions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

universe u v
variable {X : Type u} {Y : Type v}

namespace Plan

def Changes (a : Plan X) (b : Sign) : Sign → Prop
  | tip => True
  | fork d s => Grows b d ∧ a.run b ≠ a.run d ∧ Changes a d s

def Account (a : Plan X) (b : Sign) : Sign → Sign → Prop
  | tip,tip => True
  | fork d s,fork q u =>
    Listed a.questions q ∧ ¬marked b q ∧ marked d q ∧ ¬Listed u q ∧ Account a d s u
  | _,_ => False

variable {a : Plan X} {b s t q : Sign}

theorem unused (g : a.Changes b s) (h : a.Account b s t) (k : Listed t q) : ¬marked b q := by
  induction k generalizing b s with
  | here =>
    cases s
    · exact False.elim h
    exact h.2.1
  | more _ _ ih =>
    cases s
    · exact False.elim h
    exact fun m => ih g.2.2 h.2.2.2.2 (keep g.1 _ m)

theorem revisionBound (g : a.Changes b s) : ∃ t, a.Account b s t := by
  induction s generalizing b with
  | tip => exact ⟨tip,trivial⟩
  | fork d s _ ih =>
    obtain ⟨q,m,k,v⟩ := a.gains g.1 g.2.1
    obtain ⟨t,h⟩ := ih g.2.2
    exact ⟨fork q t,m,k,v,fun l => unused g.2.2 h l v,h⟩

end Plan

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
