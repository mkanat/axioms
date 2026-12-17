import ReasonProblem.Higher.Expand
import ReasonProblem.Higher.Reports

/-! Compile one bounded trial. Its tree begins with a real question
even when the requested prefix length is zero. -/
namespace ReasonProblem.Higher.Trial
open Current StabilitySearch Completions Possibility Loop Expand
open Continuum (Tree bit)
noncomputable section

def bind (f : Bool → Tree) : Tree → Tree
  | .done b => f b
  | .test p k => .test p (fun a => bind f (k a))

theorem bind_result (s : World) (f : Bool → Tree) (t : Tree) :
    result s (bind f t) = result s (f (result s t)) := by
  induction t with
  | done => rfl
  | test p k ih => exact ih _

abbrev After := Loop.State → Tree

def extend (f : After) (u : Loop.State) : Tree :=
  bind (fun b => f ⟨next u.position,Selection.front b u.seen⟩) (tree (data u.position))

def follow (k : Count) :=
  Attach.iterate (fun f : After => f initial) (fun g f => g (extend f)) k

theorem following (s : World) (k : Count) (f : After) :
    result s (follow k f) = result s (f (Attach.iterate initial (advance (look s)) k)) := by
  induction k using Attach.every generalizing f
  · rfl
  · rename_i k ih
    change result s (follow k (extend f)) = _
    rw [ih,extend,bind_result,Expand.reads]
    rfl

def begins (t : Tree) := ∃ q f, t = .test q f

theorem root (k : Count) (f : After) (h : ∀ u, begins (f u)) : begins (follow k f) := by
  induction k using Attach.every generalizing f
  · exact h initial
  · rename_i k ih
    apply ih (extend f)
    intro u
    obtain ⟨q,g,e⟩ := unfolds (data u.position)
    rw [extend,e]
    exact ⟨_,_,rfl⟩

def candidate (n z : Count) : Tree :=
  follow (depth z) (fun u => tree (Loop.table (slot (index n (proposal z)) u)))

theorem asks (n z : Count) : begins (candidate n z) :=
  root _ _ (fun _ => unfolds _)

theorem checks (s : World) (n z : Count) :
    result s (candidate n z) = tryAt (look s) n z := by
  rw [candidate,following,Expand.reads]
  rfl

end
end ReasonProblem.Higher.Trial
