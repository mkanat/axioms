import Knowing.ReflectCircuit

/-! # Recovering an actual probability from the reflected amplitude -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

namespace Circuit

variable {J : Type} [Fintype J] (q : Circuit J) (T : ℕ) (accept : J → Bool)
    (σ : Stream J)

theorem final_fold (ht : 0 < T) :
    (q.folded T accept).forward σ (2*T) = q.returning T accept σ 0 := by
  have e : mirror T 0+1 = 2*T := by unfold mirror; omega
  have g : (q.folded T accept).gate (mirror T 0) = Gate.skip J := by
    change q.foldedGate T accept (mirror T 0) = _
    simp [foldedGate,e,show ¬2*T<T by omega,show 2*T≠T by omega]
  rw [← e,forward,g,returning,ite_eq_right (Ne.symm ht.ne')]
  rfl

theorem pair (constant : ∀ t, σ t = σ 0) (t : ℕ) (le : t ≤ T) :
    dot (q.returning T accept σ t) (q.forward σ t) =
    dot (q.returning T accept σ 0) (q.forward σ 0) := by
  induction t with
  | zero => rfl
  | succ t ih =>
    have f : q.forward σ (t+1) = (q.gate t).run (phase (σ t) (q.forward σ t)) := rfl
    rw [f,Gate.dual,phase_dual,← ih (by omega)]
    have step : q.returning T accept σ t =
        phase (σ t) ((q.gate t).back (q.returning T accept σ (t+1))) := by
      rw [returning,ite_eq_right (show t ≠ T by omega),q.inward T accept σ le,
        constant t,constant (mirror T t)]
    rw [← step]

def yes (accept : J → Bool) := univ.filter fun j => accept j = true

theorem reflect_test (v : J → ℝ) :
    dot (phase accept v) v = mass v univ - 2*mass v (yes accept) := by
  unfold dot mass yes
  rw [sum_filter,mul_sum,← sum_sub_distrib]
  refine sum_congr rfl fun j _ => ?_
  cases e : accept j <;> simp [phase,e] <;> ring

theorem unit (initial : mass q.start univ = 1) (t : ℕ) :
    mass (q.forward σ t) univ = 1 := by
  induction t with
  | zero => exact initial
  | succ t ih => rwa [forward,q.run_norm,phase_mass]

variable {R C : Type} [DecidableEq C]

theorem probability (initial : mass q.start univ = 1) (ht : 0 < T)
    (L : Locations J R C) (x : Word R C) :
    (q.folded T accept).reflected L (2*T) x = mass (q.forward (phases L x) T) (yes accept) := by
  let f := phases L x
  have eq := q.pair T accept f (fun _ => rfl) T le_rfl
  have mid : q.returning T accept f T = phase accept (q.forward f T) := by simp [returning]
  rw [mid,reflect_test,q.unit f initial] at eq
  unfold reflected
  rw [q.final_fold T accept f ht,dot_sym]
  change (1 - dot (q.returning T accept f 0) (q.forward f 0))/2 = mass (q.forward f T) _
  rw [← eq]
  ring

end Circuit

end Knowing.SparseQueries
