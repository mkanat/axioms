import Knowing.SparseAdjoints

/-! # From T calls and a final test to a reflected circuit with 2T calls -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

namespace Circuit

variable {J : Type} [Fintype J] (q : Circuit J) (T : ℕ) (accept : J → Bool)
    (σ : Stream J)

def foldedGate (t : ℕ) : Gate J :=
  if t+1 < T then q.gate t else
  if t+1 = T then ((q.gate t).thenGate (.sign accept)).thenGate (q.adj t) else
  if t+1 < 2*T then q.adj (2*T-2-t) else .skip J

def folded : Circuit J where
  gate := q.foldedGate T accept
  start := q.start
  target := q.start
  start_ok := q.start_ok
  target_ok := q.start_ok
  run_norm t v := by
    unfold foldedGate
    split_ifs <;> simp [Gate.thenGate,Gate.sign,Gate.skip,adj,
      q.run_norm,q.back_norm,phase_mass]
  back_norm t v := by
    unfold foldedGate
    split_ifs <;> simp [Gate.thenGate,Gate.sign,Gate.skip,adj,
      q.run_norm,q.back_norm,phase_mass]

theorem outward {t : ℕ} (lt : t < T) :
    (q.folded T accept).forward σ t = q.forward σ t := by
  induction t with
  | zero => rfl
  | succ t ih =>
    rw [forward,forward,ih (by omega)]
    change (q.foldedGate T accept t).run _ = _
    simp [foldedGate,lt]

def returning (t : ℕ) :=
  if t = T then phase accept (q.forward σ T)
  else phase (σ (mirror T t)) ((q.folded T accept).forward σ (mirror T t))

theorem turn (ht : 0 < T) :
    (q.folded T accept).forward σ T =
      (q.gate (T-1)).back (phase accept (q.forward σ T)) := by
  have h : T-1+1 = T := by omega
  have step (p : Circuit J) : p.forward σ T =
      (p.gate (T-1)).run (phase (σ (T-1)) (p.forward σ (T-1))) :=
    congrArg (p.forward σ) h.symm
  rw [step,step q,q.outward T accept σ (by omega)]
  simp [folded,foldedGate,h,Gate.thenGate,Gate.sign,adj]

theorem inward {t : ℕ} (lt : t < T) :
    (q.folded T accept).forward σ (mirror T t) =
      (q.gate t).back (q.returning T accept σ (t+1)) := by
  by_cases e : t+1 = T
  · rw [show mirror T t = T by unfold mirror; omega,q.turn T accept σ (by omega)]
    simp [returning,e,show T-1=t by omega]
  let i := mirror T (t+1)
  have a : mirror T t = i+1 := by unfold i mirror; omega
  have b : ¬i+1 < T := by unfold i mirror; omega
  have c : i+1 ≠ T := by unfold i mirror; omega
  have d : i+1 < 2*T := by unfold i mirror; omega
  have r : 2*T-2-i=t := by unfold i mirror; omega
  have g : (q.folded T accept).gate i = q.adj t := by
    change q.foldedGate T accept i = _
    simp [foldedGate,b,c,d,r]
  rw [a,forward,g,returning,ite_eq_right e]
  rfl

end Circuit

end Knowing.SparseQueries
