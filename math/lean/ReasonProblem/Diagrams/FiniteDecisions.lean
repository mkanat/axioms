import ReasonProblem.Diagrams.ExtendingLists

/-! Each accepted formula follows from one finite stage. Stages are comparable
and preserve the earlier decisions. No infinite sequence of chosen
presentations is required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

open Quantity CollectionOrderSyntax

def extend (F : Line → Prop) (n : Count) (d : Line) := ∃ c, F c ∧ Step n c d

def At (n : Count) : Line → Prop :=
  Attach.attach (P := fun _ => Line → Prop) (fun c => c = start)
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

theorem At.often (em : Space.ClassicalCases) (s : Often start) : ∀ n, ∀ c, At n c → Often c := by
  apply Attach.every
  · intro c h
    change c = start at h
    exact h.symm ▸ s
  intro n ih c h
  obtain ⟨x,u,f⟩ := (nextAt n _).mp h
  exact f.preserves em (ih x u)

theorem At.exists (em : Space.ClassicalCases) : ∀ n, ∃ c, At n c := by
  apply Attach.every
  · exact ⟨start,rfl⟩
  rintro n ⟨c,h⟩
  obtain ⟨d,g⟩ := Step.exists em c n
  exact ⟨d,(nextAt n _).mpr ⟨c,h,g⟩⟩

theorem At.later (a : At n c) (b : At m d) (h : n ≤ₙ m) : Follows d c := by
  obtain ⟨k,rfl⟩ := h
  rw [Arithmetic.commute n k] at b
  refine Attach.every (fun i => ∀ u, At (plus i n) u → Follows u c) ?_ ?_ k d b
  · intro u g
    cases At.unique n _ _ a g
    exact .self _
  intro i f u g
  obtain ⟨x,v,t⟩ := (nextAt (plus i n) u).mp g
  exact t.keeps.pass (f x v)

def Accept (p : Line) := ∃ n c, At n c ∧ Follows c p

namespace Accept

theorem firstLine : Accept start := ⟨zero,start,rfl,.self _⟩

theorem pass (h : Accept p) (k : Follows p q) : Accept q :=
  let ⟨n,c,a,t⟩ := h
  ⟨n,c,a,t.pass k⟩

theorem pair (x : Accept p) (y : Accept q) : Accept (.and p q) := by
  obtain ⟨n,c,a,u⟩ := x
  obtain ⟨m,d,b,v⟩ := y
  rcases split_order n m with t|t
  · exact ⟨m,d,b,((a.later b t.le).pass u).pair v⟩
  exact ⟨n,c,a,u.pair ((b.later a t).pass v)⟩

theorem conjunction : Accept (.and p q) ↔ Accept p ∧ Accept q :=
  ⟨fun h => ⟨h.pass (Follows.self _).left,h.pass (Follows.self _).right⟩,
    fun h => h.1.pair h.2⟩

theorem often (em : Space.ClassicalCases) (s : Often start) (h : Accept p) : Often p :=
  let ⟨n,c,t,g⟩ := h
  (At.often em s n c t).pass g

theorem contra (em : Space.ClassicalCases) (s : Often start) (k : Accept p)
    (h : Accept (no p)) : False := by
  obtain ⟨_,_,_,_,u,v⟩ := (k.pair h).often em s _ (.one .empty)
  exact v u

theorem point (em : Space.ClassicalCases) (p : Line) :
    ∃ c, Accept (yes c p) ∨ Accept (denied c p) := by
  obtain ⟨d,k⟩ := At.exists em (next (address p))
  obtain ⟨c,j,t⟩ := (nextAt _ _).mp k
  refine ⟨c,?_⟩
  rcases t.atAddress with ⟨_,rfl⟩|⟨_,rfl⟩
  · exact .inl ⟨_,_,k,.self _⟩
  exact .inr ⟨_,_,k,.self _⟩

theorem complete (em : Space.ClassicalCases) (p : Line) : Accept p ∨ Accept (no p) := by
  obtain ⟨c,g|g⟩ := point em p
  · exact .inl (g.pass (yesStep c p).right)
  exact .inr (g.pass (noStep c p).right)

end Accept

end Approximation

end ReasonProblem.Diagrams.Reflection
