import ReasonProblem.Recognition.Diagonal

/-! If some total strategy has unbounded lengths, the resulting
partition into lengths already defeats automatic recognition. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Evidence
noncomputable section
open Classical
variable {J S : Type} [Fintype J] {r : Rule J S} {x : S} {s : Laws J}
  {C : Laws J → Prop} {m n : ℕ}

theorem length_unique (a : Ends r s x m) (b : Ends r s x n) : m = n := by
  induction a generalizing n with
  | out e =>
    cases b with
    | out => rfl
    | ask f => simp [e] at f
  | ask e _ ih =>
    cases b with
    | out f => simp [e] at f
    | ask f h =>
      rw [e] at f
      obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Sum.inr.inj f)
      exact congrArg Nat.succ (ih h)

theorem both_lengths (stop : ∀ t, C t → ∃ k, Ends r t x k)
    (lengths : ℕ → ℕ) (pick : ℕ → Prop) :
    TwoSided C (marks (fun i t => Ends r t x (lengths i)) pick) := by
  constructor
  · intro t _ h
    obtain ⟨l,g⟩ := marks_open (D := fun i t => Ends r t x (lengths i))
      (fun _ _ e => e.replay) pick t h
    exact ⟨l,fun v _ => g v⟩
  intro t c no
  obtain ⟨k,e⟩ := stop t c
  obtain ⟨l,g⟩ := e.replay
  refine ⟨l,?_⟩
  rintro v _ p ⟨i,d,a⟩
  have eq := length_unique (g v p) d
  rw [eq] at e
  exact no ⟨i,e,a⟩

theorem unbounded_gap (q : Question J) (h : ¬BoundedRuns C) :
    ∃ P, TwoSided C P ∧ Eludes C P := by
  unfold BoundedRuns at h
  push Not at h
  obtain ⟨S,r,x,t,u⟩ := h
  have stop s c := counts.mp (t s c)
  have large (n : ℕ) : ∃ k > n, ∃ s, C s ∧ Ends r s x k := by
    obtain ⟨s,c,b⟩ := u n
    obtain ⟨k,a⟩ := stop s c
    exact ⟨k,lt_of_not_ge (fun le => b k le a),s,c,a⟩
  choose bigger gt found using large
  let f (i : ℕ) := Nat.rec (motive := fun _ => ℕ) 0 (fun _ k => bigger k) i
  have inc : StrictMono f := strictMono_nat_of_lt_succ (fun i => gt (f i))
  let D (i : ℕ) (s : Laws J) := Ends r s x (f (i+1))
  have hit : ∀ i, ∃ s, C s ∧ D i s := fun i => found (f i)
  obtain ⟨pick,bad⟩ := diagonal q D hit
    (fun _ _ _ a b => Nat.succ.inj (inc.injective (length_unique a b)))
  exact ⟨_,both_lengths stop (fun i => f (i+1)) pick,bad⟩

theorem both_iff (q : Question J) : DecidesAll C ↔ BoundedRuns C := by
  refine ⟨fun a => ?_,bounded_decides q⟩
  by_contra h
  obtain ⟨P,c,g⟩ := unbounded_gap q h
  exact g.1 (((either_side q).mp (a P c)).1)

end
end ReasonProblem.Recognition
