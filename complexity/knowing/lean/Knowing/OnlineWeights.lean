import Knowing.RowRoom

/-! # From a pathwise probe rule to an adaptive error bound -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {H : ℝ} {n t k : ℕ} {a : Word R C → Weights R C}

/-- One schedule per input, agreeing up to and including the next
choice of weights whenever previous queries cannot distinguish inputs. -/
structure Online (a : Word R C → Weights R C) (n : ℕ) (H : ℝ) : Prop where
  bound : 0 ≤ H
  cost : ∀ w t, t < n → ∑ i, ∑ j, a w t i j ≤ H
  pos : ∀ w t, t < n → ∀ i j, 0 ≤ a w t i j
  causal : ∀ w v t, t < n → Same (seen (a w) t) w v → ∀ s ≤ t, a w s = a v s

def bad (a : Word R C → Weights R C) (n k : ℕ) :=
  univ.filter fun w => (k:ℝ) ≤ ∑ i, book (a w) n i (w i)

def rate (C : Type) [Fintype C] := 2 / (Fintype.card C:ℝ)

omit [DecidableEq R] [DecidableEq C] in
theorem Online.price (run : Online a n H) (w : Word R C) :
    (∑ i, ((seen (a w) n i).card:ℝ)) ≤ 2*(n*H) := by
  apply probe_price (run.pos w)
  simpa using sum_le_sum (s:=range n) (fun t h => run.cost w t (mem_range.mp h))

/-- Convert an arbitrary online load schedule to a decision tree.
The induction maintains the current book and revealed set on a box. -/
theorem Online.resume (run : Online a n H) (k : ℕ) (t : ℕ) (le : t ≤ n)
    (P : Box R C) (A : R → Finset C) (Y : R → Option C → ℝ)
    (fix : Fixed A P) (free : Free A P)
    (agree : ∀ w, Inside P w → A = seen (a w) t ∧ Y = book (a w) t) :
    Plan (rate C) k P Y (((n-t:ℕ):ℝ) * H) (restrict P (bad a n k)) := by
  induction le using Nat.decreasingInduction generalizing P A Y with
  | self =>
    rw [Nat.sub_self,Nat.cast_zero,zero_mul]
    apply Plan.finish le_rfl
    intro w hw
    obtain ⟨hb,mem⟩ := mem_filter.mp hw
    rw [(agree w mem).2]
    exact ⟨mem,fun i => book_bound (run.pos w) i _,(mem_filter.mp hb).2⟩
  | of_succ t le ih =>
    by_cases exist : ∃ w, Inside P w
    case neg =>
      exact Plan.finish (mul_nonneg (Nat.cast_nonneg _) run.bound)
        fun w h => (exist ⟨w,(mem_filter.mp h).2⟩).elim
    obtain ⟨w,mem⟩ := exist
    obtain ⟨ea,ey⟩ := agree w mem
    subst A Y
    have subset (i : R) : seen (a w) t i ⊆ seen (a w) (t+1) i :=
      seen_mono (fun s h => run.pos w s (lt_of_lt_of_le h le)) (Nat.le_succ _) i
    have fr : Free (seen (a w) (t+1)) P := by
      intro i c hc h c' hc'
      exact free i c (fun h' => hc (subset i h')) h c' (fun h' => hc' (subset i h'))
    rw [show n-t = n-(t+1)+1 by omega,Nat.cast_add,Nat.cast_one,add_mul,one_mul]
    refine book_step (run.pos w t le) (run.cost w t le) fr ?_
    refine read_all fr fun Q sub ok same => ih Q _ _ same ok ?_
    intro v hv
    have old : Inside P v := fun i => sub i (hv i)
    have eq : ∀ s < t+1, a w s = a v s := fun s h =>
      run.causal w v t le (fix w v mem old) s (Nat.le_of_lt_succ h)
    exact ⟨seen_same eq,book_same eq⟩

/-- The row mask is a parameter of the counting argument only. -/
def choices (z : R → Bool) : Box R C :=
  fun i => if z i then univ.image some else {none}

theorem Online.tree [Nonempty C] (run : Online a n H) (z : R → Bool) (k : ℕ) :
    Plan (rate C) k (choices z) (fun _ _ => 0) (n*H) (restrict (choices z) (bad a n k)) := by
  refine run.resume k 0 (Nat.zero_le _) (choices z) (fun _ => ∅) _ ?_ ?_ ?_
  · intro u v _ _ i c h
    simp at h
  · intro i c _ h c' _
    cases e : z i <;> simp [choices,e] at h ⊢
  intro w _
  exact ⟨funext fun i => (no_initial_reads (a w) i).symm,
    funext fun i => funext fun j => by simp [book]⟩

/-- Every subset of the event where the book reaches the threshold
obeys the same bound. Normalization counts marks, including the unique
dummy choice for empty rows. -/
theorem Online.error [Nonempty C] {T b : ℝ} (run : Online a n H) (z : R → Bool)
    (k : ℕ) (E : Finset (Word R C)) (ht : 0 < T) (hb : 0 < b)
    (budget : n*H*b ≤ 12*k*T^2)
    (fail : ∀ w ∈ E, (k:ℝ) ≤ ∑ i, book (a w) n i (w i)) :
    ((restrict (choices z) E).card:ℝ) ≤
      (66/((Fintype.card C:ℝ)*b/T^2))^k * ∏ i, (((choices z : Box R C) i).card:ℝ) := by
  have sub : restrict (choices z) E ⊆ restrict (choices z) (bad a n k) := by
    intro w mem
    obtain ⟨e,h⟩ := mem_filter.mp mem
    exact mem_filter.mpr ⟨mem_filter.mpr ⟨mem_univ _,fail w e⟩,h⟩
  exact (Nat.cast_le.mpr (card_le_card sub)).trans (sparse_tail
    (by exact_mod_cast Fintype.card_pos (α:=C)) hb ht budget (run.tree z k))

end Knowing.SparseQueries
