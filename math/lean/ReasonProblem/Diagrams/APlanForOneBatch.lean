import ReasonProblem.Diagrams.ChoosingWithProofQuestions

/-! Process each entry and carry forward the answer at the
first occurrence of the question of interest. The final condition proves
the answer, even if the question occurred more than once. -/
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

def carry (p : Line) (s : Sign) (v t : Line × Bool) : Line × Bool :=
  match Patterns.isEqual (code p id) s with
  | .isTrue _ => (t.1,v.2)
  | .isFalse _ => t

def walk (p : Line) : Sign → Line → Plan (Line × Bool)
  | tip,c => .leaf (c,false)
  | fork i t,c => (process i c).bind fun v =>
    (walk p t v.1).bind fun u => .leaf (carry p i v u)

def Covers (p : Line) (s : Sign) (c : Line) (t : Line × Bool) :=
  work.Scan s c t.1 ∧ (Listed s (code p id) → Nonempty (Deduction t.1 (chooses p t.2)))

variable {s i : Sign} {c p : Line} {v t : Line × Bool}

theorem carried (h : Extend i c v) (k : Covers p s v.1 t) :
    Covers p (fork i s) c (carry p i v t) := by
  unfold carry
  cases Patterns.isEqual (code p id) i with
  | isTrue u =>
    refine ⟨⟨_,h.1,k.1⟩,fun _ => ?_⟩
    obtain ⟨a⟩ := k.1.keeps
    obtain ⟨b⟩ := h.2 p u
    exact ⟨.pass a b⟩
  | isFalse u =>
    exact ⟨⟨_,h.1,k.1⟩,fun l => k.2 ((Patterns.listed.mp l).resolve_left u)⟩

theorem walked (p : Line) (s : Sign) (c : Line) : (walk p s c).Valid (Covers p s c) := by
  induction s generalizing c with
  | tip => exact ⟨rfl,fun t => (initially _ t).elim⟩
  | fork i s _ k =>
    rw [walk]
    apply (processed i c).thenDo
    intro t h
    apply (k t.1).thenDo
    exact fun _ v => carried h v

def advance (p : Line) (a : Task.State) : Plan Task.State :=
  (walk p a.1 a.2).bind fun u => .leaf (Batch.grow a.1,u.1)

theorem advanced (p : Line) (a : Task.State) : (advance p a).Valid (work.Next a) :=
  (walked p a.1 a.2).thenDo fun _ k => ⟨rfl,k.1⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
