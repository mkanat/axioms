import ReasonProblem.Recognition.Branches

/-! Number the candidate finite reply strings. Two Booleans retain
both weak directions. The unused pair cannot match a lawful answer. -/
namespace ReasonProblem.Recognition
open FiniteRecord
noncomputable section

def more (n : ℕ) := n.unpair.2
def first (n : ℕ) : Pair :=
  (decide (n.unpair.1.unpair.1 = 0),decide (n.unpair.1.unpair.2 = 0))

def guess (w i : ℕ) := first (more^[i] w)

def tag (b : Bool) : ℕ := if b then 0 else 1

def attach (b : Pair) (w : ℕ) := Nat.pair (Nat.pair (tag b.1) (tag b.2)) w

theorem covers (d : ℕ) (f : ℕ → Pair) : ∃ w, ∀ i < d, guess w i = f i := by
  induction d generalizing f with
  | zero => exact ⟨0,fun _ h => (Nat.not_lt_zero _ h).elim⟩
  | succ d ih =>
    obtain ⟨w,g⟩ := ih fun i => f (i+1)
    refine ⟨attach (f 0) w,?_⟩
    rintro (i|i) h
    · have a (b : Bool) : decide (tag b = 0) = b := by cases b <;> rfl
      simp [guess,first,attach,a]
    simpa [guess,Function.iterate_succ_apply,more,attach] using g i (Nat.lt_of_succ_lt_succ h)

theorem first_ok : Computable first := by
  have a := Primrec.unpair.comp (Primrec.fst.comp Primrec.unpair)
  have u := (relation Primrec.eq (Primrec.fst.comp a).to_comp (Computable.const 0)).decide
  have v := (relation Primrec.eq (Primrec.snd.comp a).to_comp (Computable.const 0)).decide
  exact u.pair v

theorem guess_ok : Computable₂ guess := by
  have m : Computable more := (Primrec.snd.comp Primrec.unpair).to_comp
  exact Computable₂.mk (first_ok.comp (repeated m Computable.fst Computable.snd))

theorem proposals (k : ℕ) (f : ℕ → Pair) :
    ∃ t : ℕ, t.unpair.1 = k ∧ ∀ i < k, guess t.unpair.2 i = f i := by
  obtain ⟨w,h⟩ := covers k f
  exact ⟨Nat.pair k w,by rw [Nat.unpair_pair]; exact ⟨rfl,h⟩⟩

end
end ReasonProblem.Recognition
