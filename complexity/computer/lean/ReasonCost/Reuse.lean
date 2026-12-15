import ReasonCost.Stack

/-! With Change two roles alternate. The four positions are 0, 1, x and t.
The last two are the current and spare positions. No label is allocated. -/
noncomputable section
namespace ReasonCost.Reuse

/-- The branch compares x to the two fixed endpoints, using only distances. -/
inductive ReadLast : ℝ → ℝ → Bool → ℕ → Prop where
  | stop {x t : ℝ} {b : Bool} :
      (if b then dist x 1 < dist x 0 else dist x 0 = dist x 1) →
      ReadLast x t b 0
  | step {x t : ℝ} {b : Bool} {k : ℕ} :
      dist x 0 < dist x 1 →
      2*x ∉ ([0,1,x,t] : Stock) →
      ReadLast (2*x) x b k →
      ReadLast x t b (k+1)

def start (b : Bool) (k : ℕ) : ℝ := (if b then 3 else 1) / 2^(k+2)

theorem encoded (b : Bool) (k : ℕ) :
    val (List.replicate k false ++ [b]) = start b k := by
  induction k with
  | zero => cases b <;> norm_num [val,start]
  | succ k ih =>
    rw [List.replicate_succ,List.cons_append,val,ih,start,start,pow_succ]
    ring

theorem double (b : Bool) (k : ℕ) : 2 * start b (k+1) = start b k := by
  rw [start,start,pow_succ]
  field_simp

def steps (b : Bool) (k : ℕ) := if b then k else k+1

theorem reads (b : Bool) (k : ℕ) (t : ℝ)
    (spare : 1 < t ∨ t < start b k) : ReadLast (start b k) t b (steps b k) := by
  induction k generalizing t with
  | zero =>
    cases b
    · apply ReadLast.step
      · norm_num [start,Real.dist_eq]
      · norm_num [start] at spare ⊢
        rcases spare with h|h <;> linarith
      · apply ReadLast.stop
        norm_num [start,Real.dist_eq]
    · apply ReadLast.stop
      norm_num [start,Real.dist_eq]
  | succ k ih =>
    let x := start b (k+1)
    obtain ⟨pos,lt⟩ : 0 < start b k ∧ start b k < 1 := by
      rw [← encoded]
      exact internal _
    have eq : 2*x = start b k := double b k
    have xpos : 0 < x := by linarith
    have small : 2*x < 1 := by linarith
    change 1 < t ∨ t < x at spare
    rw [show steps b (k+1) = steps b k + 1 by cases b <;> rfl]
    change ReadLast x t b (steps b k+1)
    apply ReadLast.step
    · rw [Real.dist_eq,Real.dist_eq,sub_zero,abs_of_pos xpos,abs_of_neg (by linarith : x-1 < 0)]
      linarith
    · simp only [List.mem_cons,List.not_mem_nil,or_false]
      rcases spare with h|h <;> rintro (e|e|e|e) <;> linarith
    · rw [eq]
      exact ih x (Or.inr (by linarith))

theorem four (b : Bool) (k : ℕ) :
    ReadLast (val (List.replicate k false ++ [b])) 2 b (steps b k) := by
  rw [encoded]
  exact reads b k 2 (Or.inl (by norm_num))

/-- Each doubling takes a read and a two-tie Change. There is a final
read and a return. Both instructions and the return incur dispatch. -/
theorem work (d : ℕ) : 2 * (d + 1) + (1 + 2) * d + 1 = 5*d + 3 := by omega

end ReasonCost.Reuse
