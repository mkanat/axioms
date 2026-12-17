import ReasonProblem.Recognition.Scan

/-! A finite successful trace certifies a row. A passing row
guarantees termination, possibly with an earlier passing row. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision
noncomputable section
open Classical
variable {J : Type} [Fintype J] {p : Book J} {out : Row → Bool}
  {s : Laws J} {x : Cell} {u : Row} {b : Bool}

def Seen (p : Book J) (s : Laws J) (x : Cell) :=
  ∀ j < x.2, Accept p s (x.1,j)

theorem carries (h : Seen p s x) :
    Seen p s (advance p x (answer s (p.query x))) ∧
      (advance p x (answer s (p.query x))).1.1 = x.1.1 := by
  unfold advance
  split
  · rename_i e
    refine ⟨fun j a => ?_,rfl⟩
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ a) with g|rfl
    · exact h j g
    exact e.2
  exact ⟨fun j a => (Nat.not_lt_zero j a).elim,rfl⟩

theorem sound (t : Returns answer (scan p out) s x b) (h : Seen p s x) :
    ∃ k, Pass p s (x.1.1,k) ∧ b = out (x.1.1,k) := by
  induction t with
  | @done x b e =>
    rw [scan] at e
    split at e
    · rename_i a
      exact ⟨x.1.2,⟨a.1,fun j g => h j (lt_of_lt_of_le g (not_lt.mp a.2))⟩,
        (Sum.inl.inj e).symm⟩
    contradiction
  | @query x q k b e _ ih =>
    rw [scan] at e
    split at e
    · contradiction
    cases Sum.inr.inj e
    obtain ⟨v,g⟩ := carries h
    have z := ih v
    rw [g] at z
    exact z

def Stops (p : Book J) (out : Row → Bool) (s : Laws J) (x : Cell) :=
  ∃ b, Returns answer (scan p out) s x b

theorem reaches (d : Pass p s u ∨ Stops p out s (again u)) (i : ℕ) :
    Stops p out s (u,i) := by
  by_cases h : success p (u,i)
  · exact ⟨_,.done (by rw [scan,ite_eq_left h])⟩
  suffices r : Stops p out s (advance p (u,i) (answer s (p.query (u,i)))) by
    obtain ⟨b,t⟩ := r
    exact ⟨b,.query (by rw [scan,ite_eq_right h]) t⟩
  rw [advance]
  split
  · rename_i a
    have g : i < p.width u := by_contra fun k => h ⟨a.1,k⟩
    exact reaches d (i+1)
  rename_i a
  rcases d with good|k
  · have g : i < p.width u := by_contra fun k => h ⟨good.1,k⟩
    exact (a ⟨good.1,good.2 i g⟩).elim
  exact k
termination_by p.width u - i

theorem terminates {n k : ℕ} (h : Pass p s (n,k)) :
    Stops p out s (begin n) := by
  have aux (i j : ℕ) (e : k = i+j) : Stops p out s ((n,i),0) := by
    induction j generalizing i with
    | zero =>
      rw [Nat.add_zero] at e
      subst i
      exact reaches (Or.inl h) _
    | succ j ih => exact reaches (Or.inr (ih (i+1) (by omega))) _
  exact aux 0 k (zero_add _).symm

theorem correct {n : ℕ} (t : Returns answer (scan p out) s (begin n) b) :
    ∃ k, Pass p s (n,k) ∧ b = out (n,k) :=
  sound t (fun i h => (Nat.not_lt_zero i h).elim)

end
end ReasonProblem.Recognition
