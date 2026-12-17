import ReasonProblem.Possibility.Dependence
import ReasonProblem.Possibility.Bounds

/-! The coding family has uniform bounds. We give the binary branching
argument explicitly and only in the proof. -/
namespace ReasonProblem.Possibility
open StabilitySearch Evidence Completions
noncomputable section
open Classical

def coded (s : World) := ∃ p, system p = s

namespace Cover
variable {T : Type} (P : T → World → Prop)
def Covered (p : Replies) (n : ℕ) :=
  ∃ l : List T, ∀ r, Prefix p r n → ∃ i ∈ l, P i (system r)

def child (p : Replies) (n : ℕ) (b : Bool) : Replies :=
  fun j => if j = n then b else p j

theorem join (p : Replies) (n : ℕ) (a : Covered P (child p n false) (n+1))
    (b : Covered P (child p n true) (n+1)) : Covered P p n := by
  obtain ⟨l,h⟩ := a
  obtain ⟨m,k⟩ := b
  refine ⟨l++m,fun r e => ?_⟩
  have d : Prefix (child p n (r n)) r (n+1) := by
    intro j lt
    by_cases v : j = n
    · simp [child,v]
    simp [child,v,e j (by omega)]
  cases t : r n <;> rw [t] at d
  · obtain ⟨i,u,g⟩ := h r d
    exact ⟨i,List.mem_append_left _ u,g⟩
  obtain ⟨i,u,g⟩ := k r d
  exact ⟨i,List.mem_append_right _ u,g⟩

def path : ℕ → Replies
  | 0 => fun _ => false
  | n+1 => child (path n) n (decide (Covered P (child (path n) n false) (n+1)))

theorem persists (bad : ¬Covered P (path P 0) 0) (n : ℕ) :
    ¬Covered P (path P n) n := by
  induction n with
  | zero => exact bad
  | succ n ih =>
    rw [path]
    by_cases h : Covered P (child (path P n) n false) (n+1)
    · simp only [h,decide_true]
      exact fun g => ih (join P _ _ h g)
    simp only [h,decide_false]
    exact id

def branch : Replies := fun i => path P (i+1) i

theorem follows (n : ℕ) : Prefix (path P n) (branch P) n := by
  intro i lt
  change path P n i = path P (i+1) i
  induction n,lt using Nat.le_induction with
  | base => rfl
  | succ n l ih =>
    rw [path]
    simp only [child,ite_eq_right (show i ≠ n by omega),ih]

theorem finite (observed : ∀ i, Observable answer (P i)) (covers : ∀ p, ∃ i, P i (system p)) :
    ∃ l : List T, ∀ p, ∃ i ∈ l, P i (system p) := by
  by_cases h : Covered P (path P 0) 0
  · obtain ⟨l,h⟩ := h
    exact ⟨l,fun p => h p fun i g => by omega⟩
  obtain ⟨i,m⟩ := covers (branch P)
  obtain ⟨qs,g⟩ := observed i _ m
  obtain ⟨n,s⟩ := finite_record qs
  exact False.elim (persists P h n ⟨[i],fun q e => ⟨i,List.mem_singleton.mpr rfl,
    g _ (s _ _ (fun j l => (follows P n j l).symm.trans (e j l)))⟩⟩)

end Cover

theorem covered : FiniteCover coded := by
  intro T P h g
  obtain ⟨l,e⟩ := Cover.finite P h fun p => g _ ⟨p,rfl⟩
  exact ⟨l,by rintro _ ⟨p,rfl⟩; exact e p⟩

theorem bounded : BoundedRuns coded := FiniteCover.runs covered

theorem closed : Observable answer (fun s => ¬coded s) := FiniteCover.closed covered

/-- A check on the distinction between the included and excluded cases. -/
theorem subfamily : (∀ p, decode (system p) = p) ∧ BoundedRuns coded ∧
    (∀ p qs, ∃ q, Agree answer qs (system p) (system q) ∧ system p ≠ system q) :=
  ⟨recovered,bounded,never_alone⟩

end
end ReasonProblem.Possibility
