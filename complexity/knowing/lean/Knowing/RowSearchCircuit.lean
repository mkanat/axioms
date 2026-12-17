import Knowing.SearchRows

/-! # Search and final verification as a controlled phase circuit -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid
namespace Lower

variable {R C : Type} [Fintype R] [Nonempty R] [DecidableEq C]

def mixer (R : Type) [Fintype R] : Gate (Lane R) :=
  involution hadamard hadamard_sym hadamard_inv

def diffusion (R : Type) [Fintype R] [Nonempty R] : Gate (Lane R) :=
  involution diffuse diffuse_sym diffuse_inv

omit [Nonempty R] in
theorem mix_norm (a : Vec R) : mass (hadamard a) univ = mass a univ :=
  length_eq _ hadamard_sym hadamard_inv _

theorem dif_norm (a : Vec R) : mass (diffuse a) univ = mass a univ :=
  length_eq _ diffuse_sym diffuse_inv _

def prep (j t : ℕ) (a : Vec R) := if t = j then hadamard a else a

def searchGate (R : Type) [Fintype R] [Nonempty R] (j t : ℕ) : Gate (Lane R) :=
  if t < j then
    if t+1 = j then (diffusion R).thenGate (mixer R) else diffusion R
  else mixer R

theorem prep_norm (R : Type) [Fintype R] [Nonempty R] (j : ℕ) :
    mass (prep j 0 (init R)) univ = 1 := by
  unfold prep
  split <;> simp [mix_norm,init_mass]

def search (R : Type) [Fintype R] [Nonempty R] (j : ℕ) : Circuit (Lane R) where
  gate := searchGate R j
  start := prep j 0 (init R)
  target := init R
  start_ok := (prep_norm R j).le
  target_ok := (init_mass R).le
  run_norm t v := by
    unfold searchGate
    split_ifs <;> simp [Gate.thenGate,diffusion,mixer,involution,mix_norm,dif_norm]
  back_norm t v := by
    unfold searchGate
    split_ifs <;> simp [Gate.thenGate,diffusion,mixer,involution,mix_norm,dif_norm]

theorem prefix_state (y : R → Option C) {j t : ℕ} (le : t ≤ j) :
    (search R j).forward (phases (address R C) (table y)) t =
      prep j t (lanes y (amps (density y) t)) := by
  induction t with
  | zero =>
    change prep j 0 (init R) = _
    rw [init_lanes y,amps]
  | succ t ih =>
    rw [Circuit.forward,ih (Nat.le_of_succ_le le),amps]
    change (searchGate R j t).run (phase (signs y) (prep j t _)) = _
    have sm : t < j := le
    by_cases e : t+1 = j <;>
      simp [prep,sm.ne,searchGate,sm,e,Gate.thenGate,diffusion,mixer,involution,rotate]

def final (j : ℕ) (y : R → Option C) :=
  (search R j).forward (phases (address R C) (table y)) (j+1)

theorem verify (j : ℕ) (y : R → Option C) (i : R) :
    final j y (i,false) =
      if y i = none then scalar R * (amps (density y) j).1 else 0 := by
  unfold final
  rw [Circuit.forward,prefix_state y le_rfl]
  let a := lanes y (amps (density y) j)
  have eq : (search R j).gate j = mixer R := by simp [search,searchGate]
  rw [eq]
  change hadamard (phase (signs y) (prep j j a)) (i,false) = _
  have h := congrArg (· * (scalar R * (amps (density y) j).1)) half_sq
  cases e : y i <;>
    simp [hadamard,phase,signs,signAt,address,table,e,prep,a,lanes]
  linarith only [h]

def success (R : Type) [Fintype R] := Circuit.yes (fun p : Lane R => !p.2)

theorem verified_score (j : ℕ) (y : R → Option C) :
    mass (final j y) (success R) = score (j+1) (density y) := by
  unfold mass success Circuit.yes
  rw [sum_filter,Fintype.sum_prod_type]
  simp only [Fintype.sum_bool,Bool.not_true,Bool.not_false,Bool.false_eq_true,ite_false,
    ite_true,zero_add,verify,ite_pow,zero_pow (by decide : 2 ≠ 0), mul_pow,scalar_sq]
  rw [← sum_filter,sum_const,nsmul_eq_mul]
  simp only [score,density,hits,Nat.add_sub_cancel]
  ring

end Lower

end Knowing.SparseQueries
