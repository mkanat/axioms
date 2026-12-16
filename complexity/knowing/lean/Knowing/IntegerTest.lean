import Knowing.MissingColumn
import Knowing.Pick

/-!
# Deletion and rejection tests on integers

Rows in a designated set of positions supply the coordinate vectors
at initialization. We may always delete one of these auxiliary rows
if the determinant stays positive. A genuine row can be deleted only
when the determinant also decreases by a specified fraction.
-/

noncomputable section
namespace Knowing.Table
open Matrix Finset Batch
open scoped Classical

variable {I J : Type} [Fintype J] {r : ℕ}

def lift (V : I → J → ℤ) (i : I) (j : J) : ℝ := V i j
def volume (V : I → J → ℤ) (s : Finset I) := (moment V s).det

omit [Fintype J] in
theorem cast_moment (V : I → J → ℤ) (s : Finset I) :
    (moment V s).map (fun x => (x : ℝ)) = moment (lift V) s := by
  ext
  simp [moment_apply,lift]

theorem cast_volume (V : I → J → ℤ) (s : Finset I) :
    (volume V s : ℝ) = (moment (lift V) s).det := by
  rw [volume,Int.cast_det,cast_moment]

theorem volume_pos {V : I → J → ℤ} {s : Finset I} (h : 0 < volume V s) :
    0 < (moment (lift V) s).det := by
  rw [← cast_volume]
  exact_mod_cast h

theorem volume_nonneg (V : I → J → ℤ) (s : Finset I) : 0 ≤ volume V s := by
  have h := (moment_psd (lift V) s).det_nonneg
  rw [← cast_volume] at h
  exact_mod_cast h

def Grabs (V : I → J → ℤ) (s : Finset I) (i : I) :=
  (2 * (Fintype.card J : ℤ)) * volume V (s.erase i) <
    (2 * (Fintype.card J : ℤ) - 1) * volume V s

def deletable (V : I → J → ℤ) (markers s : Finset I) :=
  s.filter fun i => 0 < volume V (s.erase i) ∧ (i ∈ markers ∨ Grabs V s i)

theorem balanced {V : I → J → ℤ} {s markers : Finset I}
    (h : 0 < volume V s) (stop : deletable V markers s = ∅) :
    Balanced (lift V) s markers := by
  intro i hi
  have eq := drop_det (volume_pos h).ne' hi
  rw [← cast_volume,← cast_volume] at eq
  have p : (0:ℝ) < volume V s := by exact_mod_cast h
  by_cases zero : volume V (s.erase i) = 0
  · left
    rw [zero,Int.cast_zero] at eq
    exact (sub_eq_zero.mp ((mul_eq_zero.mp eq.symm).resolve_left p.ne')).symm
  have no : ¬ (i ∈ markers ∨ Grabs V s i) := fun yes =>
    (notMem_empty i) (stop ▸ (show i ∈ deletable V markers s from mem_filter.mpr
      ⟨hi,lt_of_le_of_ne (volume_nonneg ..) (Ne.symm zero),yes⟩))
  obtain ⟨real,small⟩ := not_or.mp no
  refine Or.inr ⟨real,?_⟩
  have u : (2 * (Fintype.card J : ℝ) - 1) * volume V s ≤
      (2 * (Fintype.card J : ℝ)) * volume V (s.erase i) := by
    exact_mod_cast le_of_not_gt small
  rw [eq] at u
  apply le_of_mul_le_mul_right _ p
  linarith

def signs (y x : Masks r) : ℤ := if x ⬝ᵥ y then -1 else 1

def augmented (V : Masks r → J → ℤ) (s : Finset (Masks r)) (y : Masks r) :=
  let z := combine V s (signs y)
  moment V s + vecMulVec z z

def Reject (V : Masks r → J → ℤ) (s : Finset (Masks r)) (y : Masks r) :=
  (augmented V s y).det ≤ ((Fintype.card J : ℤ) + 1) * volume V s

variable {V : Masks r → J → ℤ} {s markers : Finset (Masks r)}

theorem reject_iff (h : 0 < volume V s) (y : Masks r) :
    Reject V s y ↔ form (lift V) s (combine (lift V) s (walsh y))
      (combine (lift V) s (walsh y)) ≤ (Fintype.card J : ℝ) := by
  let z := combine (lift V) s (walsh y)
  have a : (augmented V s y).map (fun x => (x : ℝ)) =
      moment (lift V) s + vecMulVec z z := by
    ext i j
    simp [augmented,moment_apply,vecMulVec_apply,z,combine,signs,lift,walsh,apply_ite]
  have pos := volume_pos h
  rw [Reject,← Int.cast_le (R:=ℝ),Int.cast_det,a,outer_det pos.ne']
  push_cast
  rw [cast_volume,mul_comm ((Fintype.card J : ℝ)+1),mul_le_mul_iff_of_pos_left pos]
  change 1 + form (lift V) s z z ≤ _ ↔ form (lift V) s z z ≤ _
  constructor <;> intro u <;> linarith

theorem has_rejection (h : 0 < volume V s) :
    (univ.filter (Reject V s)).Nonempty := by
  obtain ⟨y,low⟩ := low_energy (volume_pos h).ne'
  exact ⟨y,mem_filter.mpr ⟨mem_univ _,(reject_iff h y).mpr low⟩⟩

theorem rejected (h : 0 < volume V s) (enough : Fintype.card J < s.card)
    (stop : deletable V markers s = ∅) {y : Masks r} (hy : Reject V s y)
    (w : J → ℝ) (fit : ∀ i ∈ s, i ∉ markers → 0 < walsh y i * (lift V i ⬝ᵥ w)) :
    False :=
  impossible (volume_pos h).ne' enough (balanced h stop)
    (fun i => by unfold walsh; split <;> simp) ((reject_iff h y).mp hy) w fit

end Knowing.Table
