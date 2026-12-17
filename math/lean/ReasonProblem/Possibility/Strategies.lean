import ReasonProblem.Possibility.Uniformity
import ReasonProblem.Decision

/-! Termination and uniform bounds. A strategy in an upper bound may
have arbitrary states and may specify infinitely many different tests.
A strategy is a proof object unless finite instructions are given. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Decision Completions Evidence
variable {J S : Type} [Fintype J]

abbrev Rule (J S : Type) [Fintype J] := Strategy S (Question J) (Prop × Prop)

/-- Number of actual questions in this run. -/
inductive Ends (rule : Rule J S) (t : Laws J) : S → ℕ → Prop where
  | out {s b} : rule s = .inl b → Ends rule t s 0
  | ask {s q k n} : rule s = .inr (q,k) →
      Ends rule t (k (answer t q)) n → Ends rule t s (n+1)

variable {rule : Rule J S} {t : Laws J} {s : S} {n : ℕ}

theorem counts : (∃ b, Returns answer rule t s b) ↔ ∃ k, Ends rule t s k := by
  constructor
  · rintro ⟨b,h⟩
    induction h with
    | done e => exact ⟨_,.out e⟩
    | query e _ ih =>
      obtain ⟨n,a⟩ := ih
      exact ⟨_,.ask e a⟩
  rintro ⟨k,h⟩
  induction h with
  | out e => exact ⟨_,.done e⟩
  | ask e _ ih =>
    obtain ⟨b,a⟩ := ih
    exact ⟨_,.query e a⟩

theorem Ends.replay (a : Ends rule t s n) : Local answer (fun u => Ends rule u s n) t := by
  induction a with
  | out e => exact ⟨[],fun _ _ => .out e⟩
  | @ask s q k n e _ ih =>
    obtain ⟨qs,p⟩ := ih
    refine ⟨q::qs,fun u h => .ask e ?_⟩
    rw [← h q (List.mem_cons_self ..)]
    exact p u (fun _ g => h _ (List.mem_cons_of_mem _ g))

def BoundedRuns (C : Laws J → Prop) :=
  ∀ {S : Type} (rule : Rule J S) (s : S),
    (∀ t, C t → ∃ b, Returns answer rule t s b) →
      ∃ N, ∀ t, C t → ∃ k ≤ N, Ends rule t s k

variable {C : Laws J → Prop}

theorem FiniteCover.runs (h : FiniteCover C) : BoundedRuns C := by
  intro S r a stops
  obtain ⟨l,e⟩ := h (fun n t => Ends r t a n) (fun _ _ g => g.replay)
    fun t k => counts.mp (stops t k)
  refine ⟨l.sum,fun t k => ?_⟩
  obtain ⟨n,m,v⟩ := e t k
  exact ⟨n,List.single_le_sum (fun i _ => Nat.zero_le i) n m,v⟩

/- For the converses, repeat a specified sequence of tests until a hit.
The option `none` denotes a finished search. -/
namespace Scan
noncomputable section
open Classical

abbrev Test (J : Type) [Fintype J] := Question J × (Prop × Prop → Prop)
variable (f : ℕ → Test J)

def pass (t : Laws J) (i : ℕ) := (f i).2 (answer t (f i).1)

def advance (i : ℕ) (a : Prop × Prop) : Option ℕ :=
  if (f i).2 a then none else some (i+1)

def step : Rule J (Option ℕ)
  | none => .inl true
  | some i => .inr ((f i).1,advance f i)

theorem hit {i : ℕ} (h : pass f t i) : ∃ b, Returns answer (step f) t (some 0) b := by
  suffices ∀ n j : ℕ, i = j+n → Returns answer (step f) t (some j) true by
    exact ⟨true,this i 0 (by omega)⟩
  -- A first hit at any earlier index is also sufficient.
  intro n
  induction n with
  | zero =>
    intro j le
    have e : j = i := by omega
    subst j
    refine .query (q := (f i).1) (k := advance f i) rfl ?_
    unfold pass at h
    rw [advance,ite_eq_left h]
    exact .done rfl
  | succ n ih =>
    intro j le
    refine .query (q := (f j).1) (k := advance f j) rfl ?_
    unfold advance
    split
    · exact .done rfl
    exact ih _ (by omega)

theorem ran {i : ℕ} (h : Ends (step f) t (some i) n) :
    ∃ j < i+n, pass f t j := by
  induction n generalizing i with
  | zero =>
    cases h with
    | out e => simp [step] at e
  | succ n ih =>
    cases h with
    | @ask _ q k _ e g =>
      simp only [step,Sum.inr.injEq,Prod.mk.injEq] at e
      obtain ⟨rfl,rfl⟩ := e
      unfold advance at g
      split at g
      · exact ⟨i,by omega,by assumption⟩
      obtain ⟨j,l,a⟩ := ih g
      exact ⟨j,by omega,a⟩

theorem bound (h : BoundedRuns C) (exists_hit : ∀ t, C t → ∃ i, pass f t i) :
    ∃ N, ∀ t, C t → ∃ i < N, pass f t i := by
  have stop (t) (c : C t) : ∃ b, Returns answer (step f) t (some 0) b := by
    obtain ⟨i,u⟩ := exists_hit t c
    exact hit f u
  obtain ⟨N,e⟩ := h _ _ stop
  refine ⟨N,fun t c => ?_⟩
  obtain ⟨n,le,a⟩ := e t c
  obtain ⟨i,l,g⟩ := ran f a
  exact ⟨i,by omega,g⟩

end
end Scan
end ReasonProblem.Possibility
