import ReasonProblem.Diagrams.APlanForOneBatch

/-! Finite recursion on the requested writing. A bracket
already in the current batch needs no work. Otherwise first reach both
children, then process one batch. The blank is always present. -/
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

def seek (p : Line) : Sign → Task.State → Plan Task.State
  | tip,a => .leaf a
  | fork i j,a =>
    match Patterns.contains a.1 (fork i j) with
    | .isTrue _ => .leaf a
    | .isFalse _ =>
      (seek p i a).bind fun b => (seek p j b).bind (advance p)

def Reaches (s : Sign) (a b : Task.State) := Reach work.Next a b ∧ Listed b.1 s

theorem reaches (p : Line) (s : Sign) (a : Task.State) (v : work.At a) :
    (seek p s a).Valid (Reaches s a) := by
  induction s generalizing a with
  | tip => exact ⟨.here,Task.carryEntry v (.here _ _)⟩
  | fork i j l r =>
    rw [seek]
    cases Patterns.contains a.1 (fork i j) with
    | isTrue h => exact ⟨.here,h⟩
    | isFalse =>
      apply (l a v).thenDo
      intro b u
      apply (r b (v.compose u.1)).thenDo
      intro c k
      apply (advanced p c).map
      intro d g
      refine ⟨(u.1.compose k.1).compose (.thenGo g .here),?_⟩
      rw [g.1]
      exact Batch.bracket (Task.carryEntry k.1 u.2) k.2

def question (p : Line) : Plan Bool :=
  (seek p (code p id) work.firstState).bind fun a =>
    (walk p a.1 a.2).bind fun v => .leaf v.2

theorem valid (p : Line) : (question p).Valid (fun b => work.Accept (chooses p b)) := by
  apply (reaches p (code p id) work.firstState .here).thenDo
  intro a k
  apply (walked p a.1 a.2).thenDo
  intro t v
  have b : work.Next a (Batch.grow a.1,t.1) := ⟨rfl,v.1⟩
  obtain ⟨d⟩ := v.2 k.2
  exact Task.At.accepts (k.1.compose (.thenGo b .here)) d

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
