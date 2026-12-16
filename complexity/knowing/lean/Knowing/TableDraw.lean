import Knowing.BoardGame
import CslibFrontier.Foundations.Combinatorics.BernoulliSubset

/-! # Positive inputs and genuine negative inputs from two elementary distributions -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck Cslib.Combinatorics.BernoulliSubset

abbrev Cells (l : ℕ) := Column l × Symbol l
abbrev Table (l : ℕ) := Subsets (hrN 2 l)

def positive (l : ℕ) : Draw (Table l) where
  sample := Vector l
  trials := univ
  wt := fun _ => ((hrQ 2 l : ℝ) ^ (hrD 2 l))⁻¹
  nonneg := by intro; positivity
  mass := by
    have h := hrPolyProb_true 2 l
    simpa only [hrPolyProb,↓reduceIte,div_eq_mul_inv,sum_mul,one_mul] using h
  val := fun P => padToN (hrN 2 l) (hrGraph 2 l P)

def noise (l : ℕ) : Draw (Table l) where
  sample := Finset (Cells l)
  trials := univ.powerset
  wt := bernWeight univ (1/4)
  nonneg := bernWeight_nonneg _ (by norm_num) (by norm_num)
  mass := by
    simpa only [bernExpect,mul_one] using
      bernExpect_const (univ : Finset (Cells l)) (1/4) 1
  val := padToN (hrN 2 l)

def clean (l : ℕ) (y : Table l) : Table l := if Hard l y then ∅ else y

def negative (l : ℕ) := (noise l).map (clean l)

variable {l s : ℕ}

theorem yes_table (big : 10 ≤ l) (z : (positive l).sample) : Hard l ((positive l).val z) := by
  have le := hrN_mono_from (k:=2) (by decide) (ℓ₁:=10) (by decide) big
  unfold Hard harnikRazFn
  rw [ite_eq_left ⟨le_rfl,le⟩,hrEll_hrN (by decide) (by exact big)]
  exact ⟨z,le_rfl⟩

theorem no_table (z : (negative l).sample) : ¬ Hard l ((negative l).val z) := by
  change ¬Hard l (clean l _)
  unfold clean
  split
  · exact not_harnikRazFn_empty _ _
  exact ‹_›

theorem accident (big : 10 ≤ l) :
    (noise l).ev (fun x => ind (Hard l x)) ≤ ((4:ℝ)^l)⁻¹ := by
  have le := hrN_mono_from (k:=2) (by decide) (ℓ₁:=10) (by decide) big
  have bad : ∀ Y : Finset (Cells l), Hard l (padToN (hrN 2 l) Y) →
      ∃ P : Vector l, hrGraph 2 l P ⊆ Y := by
    intro Y h
    unfold Hard harnikRazFn at h
    rw [ite_eq_left ⟨le_rfl,le⟩,hrEll_hrN (by decide) (by exact big)] at h
    obtain ⟨P,t⟩ := h
    exact ⟨P,(padToN_subset_iff (hrQ_pos 2 l) le_rfl _ _).mp t⟩
  have prob : bernProb univ (1/4) (fun Y : Finset (Cells l) => Hard l (padToN (hrN 2 l) Y))
      ≤ ((hrQ 2 l : ℝ) ^ (hrD 2 l))⁻¹ :=
    (bernProb_mono (by norm_num) (by norm_num) fun Y _ => bad Y).trans
      (hrP2_no_sound (by decide : 2 ≤ 2) big).1
  apply prob.trans
  have q2 : (2:ℝ) ≤ hrQ 2 l := by
    exact_mod_cast (show 2 ≤ hrQ 2 l by
      unfold hrQ
      exact Nat.pow_le_pow_right (by decide : 0 < 2)
        (show 1 ≤ hrBits 2 l by unfold hrBits; omega))
  apply inv_anti₀ (by positivity)
  rw [hrD,pow_mul,show (4:ℝ) = 2^2 by norm_num]
  gcongr


theorem real_gap (big : 10 ≤ l) (D : MonotoneRealCircuit 2 (hrN 2 l) s) (τ : ℝ) :
    (positive l).ev (fun x => ind (τ ≤ D.eval x)) -
      (noise l).ev (fun x => ind (τ ≤ D.eval x)) ≤
        (s:ℝ) * ((4:ℝ)^l)⁻¹ := by
  have le := hrN_mono_from (k:=2) (by decide) (ℓ₁:=10) (by decide) big
  have bound := harnikRaz_pointwise_advantage_kary (by decide) le D τ
  dsimp only at bound
  rw [hrEll_hrN (by decide) (by exact big)] at bound
  have yes : (positive l).ev (fun x => ind (τ ≤ D.eval x)) =
      hrPolyProb 2 l (fun P => τ ≤ D.eval (padToN (hrN 2 l) (hrGraph 2 l P))) := by
    simp only [positive,Draw.ev,ind,hrPolyProb,div_eq_mul_inv,sum_mul]
    exact sum_congr rfl (fun _ _ => mul_comm ..)
  rw [yes]
  exact bound

theorem raw_gap {g : Signal (Table l)} (big : 10 ≤ l) (run : Computes (bits (hrN 2 l)) s g) :
    (positive l).ev (fun x => ind (g x)) - (noise l).ev (fun x => ind (g x)) ≤
      (s:ℝ) * ((4:ℝ)^l)⁻¹ := by
  obtain ⟨A,h,ha⟩ := run
  obtain ⟨C,m⟩ := translate h
  obtain ⟨w,ok⟩ := m _ ha
  let D := {C with out := w}
  have eq : g = fun x => 1 ≤ D.eval x := funext fun x => propext (by
    unfold D
    rw [rewire]
    exact (ok x).symm)
  rw [eq]
  exact real_gap big D 1

theorem clean_gap {g : Signal (Table l)} (big : 10 ≤ l) :
    (noise l).ev (fun x => ind (g x)) ≤
      (negative l).ev (fun x => ind (g x)) + ((4:ℝ)^l)⁻¹ := by
  apply le_trans _ (add_le_add_right (accident big) _)
  rw [negative,Draw.mapped,← Draw.add]
  apply Draw.mono
  intro y
  unfold clean ind
  split_ifs <;> norm_num

set_option maxHeartbeats 750000 in
def hardTrial (l : ℕ) (big : 10 ≤ l) :
    Trial (bits (hrN 2 l)) (Hard l) ∅ ((4:ℝ)^l)⁻¹ where
  yes := positive l
  no := negative l
  accept := fun z => yes_table (l:=l) big z
  reject := fun z => no_table (l:=l) z
  base := not_harnikRazFn_empty 2 (hrN 2 l)
  low := by
    rintro _ (⟨a,rfl⟩|⟨i,rfl⟩) x
    · exact id
    simp
  fixed := fun p => .inl ⟨p,rfl⟩
  gap := by
    intro t g h
    linarith only [raw_gap big h,clean_gap (g:=g) big]

end Knowing.Packing
