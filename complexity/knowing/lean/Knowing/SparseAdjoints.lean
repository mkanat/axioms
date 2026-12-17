import Knowing.SparseQuantum

/-! # Reversing free gates and reflecting the answer subspace -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J : Type} [Fintype J]

theorem dot_sym (a b : J → ℝ) : dot a b = dot b a :=
  sum_congr rfl fun _ _ => mul_comm _ _

theorem dot_mass (a : J → ℝ) : dot a a = mass a univ :=
  sum_congr rfl fun _ _ => (sq _).symm

theorem cosine (a b : J → ℝ) :
    gap a b ^ 2 = mass a univ + mass b univ - 2*dot a b := by
  unfold mass dot
  rw [gap_sq,mul_sum,← sum_add_distrib,← sum_sub_distrib]
  exact sum_congr rfl fun j _ => by ring

theorem zero_gap {u v : J → ℝ} (e : gap u v ^ 2 = 0) : u = v := by
  funext j
  have h := single_le_sum (s:=univ) (f:=fun i => (u i - v i)^2)
    (fun i _ => sq_nonneg _) (mem_univ j)
  rw [← gap_sq,e] at h
  nlinarith only [h]

def Gate.skip (J : Type) [Fintype J] : Gate J := ⟨id,id,fun _ _ => rfl,fun _ _ => rfl⟩

def Gate.thenGate (g h : Gate J) : Gate J where
  run := h.run ∘ g.run
  back := g.back ∘ h.back
  dual v w := by rw [Function.comp_apply,Function.comp_apply,h.dual,g.dual]
  iso v w := by rw [Function.comp_apply,Function.comp_apply,h.iso,g.iso]

def Gate.sign (p : J → Bool) : Gate J :=
  ⟨phase p,phase p,phase_dual p,phase_iso p⟩

namespace Circuit

variable (q : Circuit J)

theorem inverse_right (t : ℕ) (v : J → ℝ) :
    (q.gate t).run ((q.gate t).back v) = v := by
  symm
  apply zero_gap
  rw [cosine,(q.gate t).dual,dot_mass,q.run_norm,q.back_norm]
  ring

theorem inverse_iso (t : ℕ) (v w : J → ℝ) :
    gap ((q.gate t).back v) ((q.gate t).back w) = gap v w := by
  rw [← (q.gate t).iso,q.inverse_right,q.inverse_right]

def adj (t : ℕ) : Gate J where
  run := (q.gate t).back
  back := (q.gate t).run
  dual v w := by rw [dot_sym,← (q.gate t).dual,dot_sym v]
  iso := q.inverse_iso t

end Circuit

end Knowing.SparseQueries
