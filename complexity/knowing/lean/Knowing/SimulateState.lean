import Knowing.SimulateProbability

/-! # Estimating the entire final state with a single sweep -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]

namespace Circuit

variable (q : Circuit J) (L : Locations J R C) (T : ℕ) (H : ℝ)

def stateOut (x : Word R C) := q.forward (q.scan L H T x) T

omit [Fintype R] in
theorem process_short (ht : 0 < T) : Process L H T (q.route L H T) := by
  have proc := q.process L H T ht
  exact ⟨proc.start,fun x t lt => proc.size x t (by omega),
    fun x y s le => proc.step x y s (by omega)⟩

omit [Fintype R] in
theorem state_visible (ht : 0 < T) (hH : 0 ≤ H) (x y : Word R C)
    (agree : Same (seen (q.schedule L H T x) T) x y) :
    q.stateOut L T H x = q.stateOut L T H y := by
  obtain ⟨_,pre⟩ := (q.process_short L T H ht).visible hH (x:=x) (y:=y) agree
  have early (s : ℕ) (lt : s < T) :
      q.current L H T x s = q.current L H T y s := (pre s lt).2
  have fw (s : ℕ) (le : s ≤ T) :
      q.forward (q.scan L H T x) s = q.forward (q.scan L H T y) s := by
    induction s with
    | zero => rfl
    | succ s ih =>
      rw [(q.direct L H T x).approx s le,(q.direct L H T y).approx s le,early s le,ih (by omega)]
  exact fw T le_rfl

theorem distance (x : Word R C) (hH : 0 ≤ H) :
    H * gap (q.forward (phases L x) T) (q.stateOut L T H x) ^ 2 ≤
      4*T*(∑ i, book (q.schedule L H T x) T i (x i)) := by
  let v := q.forward (q.scan L H T x)
  have eq : ∑ i, book (q.schedule L H T x) T i (x i) =
      H * lost T (phases L x) (q.current L H T x) v := by
    unfold schedule
    rw [single_book]
    apply congrArg (H * ·)
    unfold lost
    apply sum_congr rfl
    intro s hs
    have direct : q.route L H T x s = v s := by
      simp [route,inputs,joined,v,mem_range.mp hs]
    rw [direct]
    rfl
  rw [eq]
  exact (mul_le_mul_of_nonneg_left (q.direct L H T x).state_bound hH).trans_eq
    (by unfold v; ring)

theorem simulate_state [Nonempty C] (k : ℕ) (ε : ℝ)
    (ht : 1 ≤ T) (hk : 1 ≤ k) (he : 0 < ε) :
    Simulates T (8*T*k/ε^2) (16*k*(T:ℝ)^2/ε^2)
      ((66/((Fintype.card C:ℝ)*ε^2/(T:ℝ)^2))^k)
      (fun x y => gap (q.forward (phases L x) T) y < ε) := by
  let a : ℝ := 8*T*k/ε^2
  have hp : 0 < a := by unfold a; positivity
  have run : Online (q.schedule L a T) T a := (q.process_short L T a ht).online hp.le
  refine ⟨_,q.stateOut L T a,run,q.state_visible L T a ht hp.le,fun x => ?_,fun z => ?_⟩
  · refine (run.price x).trans_eq ?_
    unfold a
    ring
  apply run.error z k _ (by positivity) (by positivity : 0 < ε^2)
  · unfold a
    field_simp
    nlinarith
  intro x bad
  have lower := not_lt.mp (mem_filter.mp bad).2
  have e := (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ he.le lower 2) hp.le).trans
    (q.distance L T a x hp.le)
  have eq : a*ε^2 = 8*T*k := by unfold a; field_simp
  rw [eq] at e
  apply le_of_mul_le_mul_left _ (show (0:ℝ) < 4*T by positivity)
  linarith only [e,show 0 ≤ (T:ℝ)*k by positivity]

end Circuit

end Knowing.SparseQueries
