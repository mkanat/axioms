import Knowing.JoinedSweeps

/-! # Forward and adjoint evaluation with a prescribed stream of answers -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J : Type} [Fintype J] {n : ℕ}

abbrev Stream (J : Type) := ℕ → J → Bool

/-- A fixed sequence of phase calls with known orthogonal gates.
The terminal vector is the direction in which we take the amplitude. -/
structure Circuit (J : Type) [Fintype J] where
  gate : ℕ → Gate J
  start : J → ℝ
  target : J → ℝ
  start_ok : mass start univ ≤ 1
  target_ok : mass target univ ≤ 1
  run_norm : ∀ s v, mass ((gate s).run v) univ = mass v univ
  back_norm : ∀ s v, mass ((gate s).back v) univ = mass v univ

theorem phase_mass (f : J → Bool) (v : J → ℝ) :
    mass (phase f v) univ = mass v univ := by
  exact sum_congr rfl fun j _ => by cases e : f j <;> simp [phase,e]

namespace Circuit

variable (q : Circuit J)

def forward (f : Stream J) : States J
  | 0 => q.start
  | s+1 => (q.gate s).run (phase (f s) (forward f s))

def reverseAt (n : ℕ) (f : Stream J) : States J
  | 0 => q.target
  | s+1 => phase (f (n+s)) ((q.gate (n-1-s)).back (reverseAt n f s))

def back (n : ℕ) (f : Stream J) (t : ℕ) := q.reverseAt n f (n-t)
def adjoint (n : ℕ) (f : Stream J) (t : ℕ) := (q.gate t).back (q.back n f (t+1))
def inputs (n : ℕ) (f : Stream J) := joined n (q.forward f) (q.adjoint n f)

theorem winding (f : Stream J) (t : ℕ) (lt : t < n) :
    q.back n f t = phase (f (mirror n t)) (q.adjoint n f t) := by
  simp only [back,adjoint]
  rw [show n-t = n-(t+1)+1 by omega,reverseAt]
  rw [show n+(n-(t+1)) = mirror n t by unfold mirror; omega,
    show n-1-(n-(t+1)) = t by omega]

theorem end_back (n : ℕ) (f : Stream J) : q.back n f n = q.target := by
  simp [back,reverseAt]

theorem forward_norm (f : Stream J) (t : ℕ) : mass (q.forward f t) univ ≤ 1 := by
  induction t with
  | zero => exact q.start_ok
  | succ t ih => rwa [forward,q.run_norm,phase_mass]

theorem reverse_norm (n : ℕ) (f : Stream J) (t : ℕ) :
    mass (q.reverseAt n f t) univ ≤ 1 := by
  induction t with
  | zero => exact q.target_ok
  | succ t ih => rwa [reverseAt,phase_mass,q.back_norm]

theorem inputs_norm (n : ℕ) (f : Stream J) (t : ℕ) : mass (q.inputs n f t) univ ≤ 1 := by
  unfold inputs joined
  split
  · exact q.forward_norm f t
  rw [adjoint,q.back_norm]
  exact q.reverse_norm n f _

theorem inputs_start (hn : 0 < n) (f : Stream J) : q.inputs n f 0 = q.start := by
  simp [inputs,joined,hn,forward]

/-- The next incoming vector is independent of later answers. The
middle step resets to the terminal direction. -/
theorem inputs_step {f b : Stream J} {s : ℕ} (lt : s+1 < 2*n)
    (v : q.inputs n f s = q.inputs n b s) (p : f s = b s) :
    q.inputs n f (s+1) = q.inputs n b (s+1) := by
  by_cases a : s+1 < n
  · have lower : s < n := by omega
    simp only [inputs,joined,lower,a,ite_true] at v ⊢
    rw [forward,forward,p,v]
  by_cases e : s+1 = n
  · rw [e]
    simp only [inputs,joined,lt_self_iff_false,ite_false,
      adjoint,show mirror n n + 1 = n by unfold mirror; omega,end_back]
  have high : ¬s < n := by omega
  let t := mirror n s
  have sm : t < n := by unfold t mirror; omega
  have eq : mirror n (s+1)+1 = t := by unfold t mirror; omega
  have mid : mirror n t = s := by unfold t mirror; omega
  simp only [inputs,joined,high,a,ite_false] at v ⊢
  rw [adjoint,adjoint,eq,q.winding f t sm,q.winding b t sm,mid,p]
  change q.adjoint n f t = q.adjoint n b t at v
  rw [v]

end Circuit

end Knowing.SparseQueries
