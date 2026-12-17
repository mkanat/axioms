import Knowing.ThirdCode

/-! # A single affine language at the standard bounded-error threshold -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

variable {r d : ℕ} {J : Type} [Fintype J] [DecidableEq J]

abbrev Program (r d : ℕ) (J : Type) [Fintype J] :=
  Masks (r+6) → Masks d → Experiment (Space r) J

def averageRead (P : Program r d J) (q : Masks (r+6)) :=
  marginal fun z => (P q z).read

def score (P : Program r d J) (R : Operator (Space r)) (w : Key r) (s : Bool) :=
  (∑ q, ∑ z, (P q z).probability R (affine (slope w) s q)) /
    ((Fintype.card (Masks (r+6)):ℝ) * Fintype.card (Masks d))

theorem score_eq (P : Program r d J) {R : Operator (Space r)} (h : State R)
    (w : Key r) (s : Bool) :
    score P R w s = accuracy (averageRead P) R (slope w) s := by
  simp only [score,accuracy,averageRead,marginal_success,Experiment.observed _ h,←sum_div]
  simp only [div_eq_mul_inv,_root_.mul_inv_rev]
  ring

def certificate (P : Program r d J) (w : Key r) (s : Bool) :=
  moment (averageRead P) (slope w) 2 ≤ 2/9 ∧
    s = offset (moment (averageRead P) (slope w) 3)

theorem find (P : Program r d J) : ∃ v : Key r × Bool, certificate P v.1 v.2 := by
  have h : (allowed r).Nonempty := univ_nonempty.image _
  obtain ⟨a,ha,small⟩ := selected_small (averageRead P) (allowed r) h (room r).le
  obtain ⟨w,_,rfl⟩ := mem_image.mp ha
  norm_num at small
  exact ⟨(w,offset (moment (averageRead P) (slope w) 3)),small,rfl⟩

theorem limit (P : Program r d J) {w : Key r} {s : Bool} (h : certificate P w s)
    {R : Operator (Space r)} (ok : State R) : score P R w s ≤ 2/3 := by
  rw [score_eq P ok,h.2]
  have high := selected_offset (averageRead P) (slope w) (by norm_num : (0:ℝ) < 1/3)
    (by norm_num; exact h.1) ok
  norm_num at high
  exact high

/-- The input has r(n)+6 active bits and d(n) other bits. The decoder
is given r(n)+3 qubits of advice. No advice may depend on the input. -/
theorem diagonal (r d : ℕ → ℕ) (W : ℕ → ℕ → Type)
    [∀ i n, Fintype (W i n)] [∀ i n, DecidableEq (W i n)]
    (P : ∀ i n, Program (r n) (d n) (W i n)) :
    ∃ L : ∀ n, Key (r n) × Bool,
      (∀ n, certificate (P n.unpair.1 n) (L n).1 (L n).2) ∧
      (∀ n, ∃ R : Operator (Space (r n)), State R ∧
        ∀ q, (read q).success R (affine (slope (L n).1) (L n).2 q) = 2/3) ∧
      ∀ i k : ℕ, ∃ n ≥ k, ∀ R, State R →
        score (P i n) R (L n).1 (L n).2 ≤ 2/3 := by
  choose L ok using fun n => find (P n.unpair.1 n)
  refine ⟨L,ok,fun n => ?_,fun i k => ?_⟩
  · exact ⟨store (L n).1 (L n).2,valid _ _,exact_probability _ _⟩
  · refine ⟨Nat.pair i k,Nat.right_le_pair i k,fun R state => ?_⟩
    have h := ok (Nat.pair i k)
    rw [Nat.unpair_pair] at h
    exact limit _ h state

end Knowing.AffineAdvice.Three
