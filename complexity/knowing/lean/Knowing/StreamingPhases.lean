import Knowing.PhaseCircuit

/-! # Computing the phase stream without looking ahead -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]

/-- After m iterations a strictly causal map has settled on the first
m answers. A streaming implementation evaluates each position once. -/
theorem settle {A : Type} (F : (ℕ → A) → ℕ → A) (d : ℕ → A) (n : ℕ)
    (strict : ∀ f b t, t < n → (∀ i < t, f i = b i) → F f t = F b t) :
    ∀ t < n, (F^[n]) d t = F ((F^[n]) d) t := by
  induction n with
  | zero => simp
  | succ n ih =>
    intro t lt
    rw [Function.iterate_succ_apply']
    exact strict _ _ t lt fun i hi =>
      ih (fun f b j hj => strict f b j (Nat.lt_succ_of_lt hj)) i (by omega)

namespace Circuit

variable (q : Circuit J) (L : Locations J R C) (H : ℝ) (n : ℕ)

def update (x : Word R C) (f : Stream J) := observed L H x (q.inputs n f)

def scan (x : Word R C) := ((q.update L H n x)^[2*n]) (fun _ _ => false)

def route (x : Word R C) := q.inputs n (q.scan L H n x)

omit [Fintype R] in
theorem scan_eq (x : Word R C) :
    ∀ t < 2*n, q.scan L H n x t = observed L H x (q.route L H n x) t := by
  refine settle (q.update L H n x) (fun _ _ => false) (2*n) ?_
  intro f b t lt eq
  have pre : ∀ s ≤ t, q.inputs n f s = q.inputs n b s := by
    intro s
    induction s with
    | zero =>
      intro _
      rw [q.inputs_start (show 0 < n by omega),q.inputs_start (show 0 < n by omega)]
    | succ s ih =>
      intro le
      exact q.inputs_step (le.trans_lt lt) (ih (by omega)) (eq s le)
  have same : ∀ s < t+1, weightsFor L H (q.inputs n f) s = weightsFor L H (q.inputs n b) s :=
    fun s le => by simp [weightsFor,pre s (Nat.le_of_lt_succ le)]
  unfold update observed
  rw [seen_same same]

omit [Fintype R] in
theorem process (hn : 0 < n) : Process L H (2*n) (q.route L H n) where
  start x y := (q.inputs_start hn _).trans (q.inputs_start hn _).symm
  size x s _ := q.inputs_norm _ _ _
  step x y s le same bits := by
    apply q.inputs_step le same
    have lt : s < 2*n := by omega
    rw [q.scan_eq L H n x s lt,q.scan_eq L H n y s lt]
    exact bits

def schedule (x : Word R C) := weightsFor L H (q.route L H n x)

theorem lawful (hn : 0 < n) (hH : 0 ≤ H) : Online (q.schedule L H n) (2*n) H :=
  (q.process L H n hn).online hH

def current (x : Word R C) (t : ℕ) := first L H n x (q.forward (q.scan L H n x))
  (q.adjoint n (q.scan L H n x)) t

def reversed (x : Word R C) (t : ℕ) := second L H n x (q.forward (q.scan L H n x))
  (q.adjoint n (q.scan L H n x)) t

omit [Fintype R] in
theorem direct (x : Word R C) :
    Forward n q.gate (phases L x) (q.current L H n x)
      (q.forward (phases L x)) (q.forward (q.scan L H n x)) where
  start := rfl
  actual _ _ := rfl
  approx t lt := by
    rw [forward]
    exact congrArg (fun a => (q.gate t).run (phase a (q.forward (q.scan L H n x) t)))
      (q.scan_eq L H n x t (by omega))

omit [Fintype R] in
theorem inverse (x : Word R C) :
    Backward n q.gate (q.reversed L H n x)
      (q.back n (q.scan L H n x)) (q.adjoint n (q.scan L H n x)) where
  gate _ _ := rfl
  approx t lt := by
    rw [q.winding _ t lt]
    exact congrArg (fun a => phase a (q.adjoint n (q.scan L H n x) t))
      (q.scan_eq L H n x (mirror n t) (by unfold mirror; omega))

end Circuit

end Knowing.SparseQueries
