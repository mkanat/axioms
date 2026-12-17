import Knowing.PhaseAddresses

/-! # The chosen weights depend only on previously observed bits -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]

abbrev States (J : Type) := ℕ → J → ℝ

def weightsFor (L : Locations J R C) (H : ℝ) (r : States J) : Weights R C :=
  fun s => allocated L H (r s)

def observed (L : Locations J R C) (H : ℝ) (x : Word R C) (r : States J)
    (s : ℕ) := learned x (seen (weightsFor L H r) (s+1)) ∘ L

/-- r s is the incoming vector *before* applying phase s. The next
vector may be any fixed function of this vector and the observed phases. -/
structure Process (L : Locations J R C) (H : ℝ) (n : ℕ)
    (r : Word R C → States J) : Prop where
  start : ∀ x y, r x 0 = r y 0
  size : ∀ x s, s < n → mass (r x s) univ ≤ 1
  step : ∀ x y s, s+1 < n → r x s = r y s →
    observed L H x (r x) s = observed L H y (r y) s → r x (s+1) = r y (s+1)

variable {L : Locations J R C} {H : ℝ} {n t : ℕ} {r : Word R C → States J}
    {x y : Word R C}

omit [Fintype R] in
theorem Process.equal_phase (h : 0 ≤ H) (xy : Same (seen (weightsFor L H (r x)) t) x y)
    (s : ℕ) (le : s < t) (eq : ∀ i ≤ s, r x i = r y i) :
    observed L H x (r x) s = observed L H y (r y) s := by
  have e : ∀ i < s+1, weightsFor L H (r x) i = weightsFor L H (r y) i := by
    intro i hi
    unfold weightsFor
    rw [eq i (Nat.le_of_lt_succ hi)]
  have sub : ∀ i, seen (weightsFor L H (r x)) (s+1) i ⊆ seen (weightsFor L H (r x)) t i :=
    seen_mono (fun _ _ => alloc_pos h _ _) le
  unfold observed
  rw [← seen_same e,learned_same (y:=y) (x:=x) (A:=seen (weightsFor L H (r x)) (s+1))
    (fun i j hj => xy i j (sub i hj))]

omit [Fintype R] in
theorem Process.history (proc : Process L H n r) (h : 0 ≤ H) (_le : t ≤ n)
    (xy : Same (seen (weightsFor L H (r x)) t) x y) :
    ∀ s ≤ t, s < n → r x s = r y s := by
  intro s
  induction s using Nat.strong_induction_on with
  | ind s ih =>
    intro sub sm
    cases s with
    | zero => exact proc.start x y
    | succ s =>
      have pre : ∀ i ≤ s, r x i = r y i :=
        fun i hi => ih i (Nat.lt_succ_of_le hi) (by omega) (by omega)
      exact proc.step x y s sm (pre _ le_rfl) (Process.equal_phase h xy s sub pre)

theorem Process.online (proc : Process L H n r) (h : 0 ≤ H) :
    Online (fun x => weightsFor L H (r x)) n H where
  bound := h
  cost x s sm := alloc_sum h L (proc.size x s sm)
  pos _ _ _ := alloc_pos h _ _
  causal x y t sm xy s le := by
    have same := proc.history h sm.le xy s le (le.trans_lt sm)
    simp [weightsFor,same]

/-- The actual marked cells, counted at their times of omission.
The book retains a charge even if its address is later revealed. -/
theorem single_book (L : Locations J R C) (H : ℝ) (x : Word R C) (v : States J) (n : ℕ) :
    ∑ i, book (weightsFor L H v) n i (x i) =
      H * lost n (fun _ => signAt x ∘ L) (observed L H x v) v := by
  unfold book lost
  rw [sum_comm,mul_sum]
  exact sum_congr rfl fun t _ => paid (s:=t) (L:=L) (v:=v t) (H:=H) x rfl

omit [Fintype R] in
theorem Process.visible (proc : Process L H n r) (h : 0 ≤ H)
    (xy : Same (seen (weightsFor L H (r x)) n) x y) :
    seen (weightsFor L H (r x)) n = seen (weightsFor L H (r y)) n ∧
    ∀ s < n, r x s = r y s ∧ observed L H x (r x) s = observed L H y (r y) s := by
  have eq (s : ℕ) (hs : s < n) := proc.history h le_rfl xy _ hs.le hs
  refine ⟨seen_same (fun s hs => by simp [weightsFor,eq s hs]),fun s hs => ⟨eq s hs,?_⟩⟩
  exact Process.equal_phase h xy s hs fun i hi => eq i (hi.trans_lt hs)

end Knowing.SparseQueries
