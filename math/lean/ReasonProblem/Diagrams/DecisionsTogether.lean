import ReasonProblem.Diagrams.DecideLine

/-! Membership in the complete theory has a witness at one finite stage. Any
two such witnesses can be combined. There is no sequence of selected proofs or
choices in the definition. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Quantity CollectionOrderSyntax

def extend (F : Line → Prop) (n : Count) (d : Line) := ∃ c, F c ∧ Step n c d

def At (n : Count) : Line → Prop :=
  Attach.attach (P := fun _ => Line → Prop) (fun c => c = initial)
    (fun j f => extend f j) n

variable {n m : Count} {c d p q : Line}

theorem nextAt (n : Count) (d : Line) :
    At (next n) d ↔ ∃ c, At n c ∧ Step n c d := by
  unfold At
  rw [Attach.continue_at]
  exact Iff.rfl

theorem At.unique : ∀ n, ∀ c d, At n c → At n d → c = d := by
  apply Attach.every
  · exact fun _ _ h k => Eq.trans h (Eq.symm k)
  intro n ih c d h k
  obtain ⟨x,u,f⟩ := (nextAt n _).mp h
  obtain ⟨y,v,g⟩ := (nextAt n _).mp k
  cases ih _ _ u v
  exact f.unique g

theorem At.consistent : ∀ n, ∀ c, At n c → Possible c := by
  apply Attach.every
  · intro c h
    change c = initial at h
    exact h.symm ▸ possibleStart
  intro n ih c h
  obtain ⟨x,u,f⟩ := (nextAt n _).mp h
  exact f.preserves (ih x u)

theorem At.exists (em : Space.ClassicalCases) : ∀ n, ∃ c, At n c := by
  apply Attach.every
  · exact ⟨initial,rfl⟩
  rintro n ⟨c,h⟩
  obtain ⟨d,g⟩ := Step.exists em c n
  exact ⟨d,(nextAt n _).mpr ⟨c,h,g⟩⟩

theorem At.later (a : At n c) (b : At m d) (h : n ≤ₙ m) : Consequence d c := by
  obtain ⟨k,rfl⟩ := h
  rw [Arithmetic.commute n k] at b
  refine Attach.every (fun i => ∀ u, At (plus i n) u → Consequence u c) ?_ ?_ k d b
  · intro u g
    cases At.unique n _ _ a g
    exact .self _
  intro i f u g
  obtain ⟨x,v,t⟩ := (nextAt (plus i n) u).mp g
  exact t.keeps.pass (f x v)

def Accept (p : Line) := ∃ n c, At n c ∧ Consequence c p

namespace Accept

theorem start : Accept initial := ⟨zero,initial,rfl,.self _⟩

theorem pass (h : Accept p) (k : Consequence p q) : Accept q :=
  let ⟨n,c,a,t⟩ := h
  ⟨n,c,a,t.pass k⟩

theorem theoremOf (h : Theorem p) : Accept p := start.pass (.ofTheorem h)

theorem pair (x : Accept p) (y : Accept q) : Accept (.and p q) := by
  obtain ⟨n,c,a,u⟩ := x
  obtain ⟨m,d,b,v⟩ := y
  rcases split_order n m with t|t
  · exact ⟨m,d,b,((a.later b t.le).pass u).pair v⟩
  exact ⟨n,c,a,u.pair ((b.later a t).pass v)⟩

theorem mp (x : Accept (.imp p q)) (y : Accept p) : Accept q :=
  (x.pair y).pass ((Consequence.self _).left.mp (Consequence.self _).right)

theorem clean : ¬Accept .absurd := fun ⟨n,c,a,g⟩ => At.consistent n c a g

theorem contra (x : Accept p) (y : Accept (neg p)) : False := clean (y.mp x)

theorem fullStep (em : Space.ClassicalCases) (p : Line) :
    ∃ c d, At (index p) c ∧ At (next (index p)) d ∧ Decision c p d := by
  obtain ⟨d,k⟩ := At.exists em (next (index p))
  obtain ⟨c,j,t⟩ := (nextAt _ _).mp k
  exact ⟨c,d,j,k,t.atIndex⟩

theorem complete (em : Space.ClassicalCases) (p : Line) : Accept p ∨ Accept (neg p) := by
  obtain ⟨c,d,_,a,g⟩ := fullStep em p
  rcases g with ⟨_,rfl⟩|⟨_,rfl⟩
  · exact .inl ⟨_,_,a,(Consequence.self _).right⟩
  exact .inr ⟨_,_,a,(refuseStep _ _).right⟩

end Accept

end Henkin

end ReasonProblem.Diagrams.Reflection
