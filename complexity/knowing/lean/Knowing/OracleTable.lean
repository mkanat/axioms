import Knowing.OracleGap
import Knowing.RealTable
import Knowing.ReadCells

/-! # Transferring the oracle lower bound to polynomial tables -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset Cslib.Circuits.Monotone.RealWPluck
open Split Inversions

variable {l t Z s n : ℕ} {Ω : Type} {base : Set (Signal Ω)} {u : Signal Ω}

theorem table_flat (big : 10 ≤ l) : Flat (hrGraph 2 l) (hrQ 2 l) (2*l) := by
  intro C le
  change (hrQ 2 l)^C.card * (through C).card ≤ Fintype.card (Vector l)
  by_cases emp : through C = ∅
  · simp [emp]
  obtain ⟨p,h⟩ := ne_empty_iff_nonempty.mp emp
  rw [mul_comm,through_count big C (isValid_subset (mem_filter.mp h).2 (isValid_hrGraph 2 l p)) le,
    Fintype.card_fun,Fintype.card_fin,Fintype.card_fin,hrD]

theorem padded {a : Signal (Table l)} (one : 1 ≤ t) (bit : a ∈ bits (hrN 2 l)) :
    narrow t (a ∘ padToN (hrN 2 l) : Test (Cells l)) := by
  rcases bit with ⟨z,rfl⟩|⟨i,rfl⟩
  · exact ⟨fun _ _ _ => id,fun _ h => ⟨∅,empty_subset _,by simp,h⟩⟩
  constructor
  · intro A B sub h
    obtain ⟨u,x,y,m,e⟩ := mem_filter.mp (show i ∈ padToN (hrN 2 l) A from h)
    exact mem_filter.mpr ⟨u,x,y,sub m,e⟩
  intro W h
  obtain ⟨u,x,y,m,e⟩ := mem_filter.mp (show i ∈ padToN (hrN 2 l) W from h)
  refine ⟨{(x,y)},singleton_subset_iff.mpr m,by simpa using one,?_⟩
  exact mem_filter.mpr ⟨u,x,y,mem_singleton_self _,e⟩

theorem uniform_table (l : ℕ) (g : Signal (Table l)) :
    (positive l).ev (fun x => ind (g x)) =
    (accepts (hrGraph 2 l) (g ∘ padToN (hrN 2 l))).card / (Fintype.card (Vector l):ℝ) := by
  simp only [Draw.ev,positive,accepts,Function.comp_apply,ind,Fintype.card_fun,
    Fintype.card_fin,Nat.cast_pow,div_eq_mul_inv,card_filter,Nat.cast_sum,Nat.cast_ite,
    Nat.cast_one,Nat.cast_zero,sum_mul]
  exact sum_congr rfl fun _ _ => mul_comm ..

abbrev TableBudget (l n t Z : ℕ) := Budget (hrGraph 2 l) (hrQ 2 l) (2*l) n t Z
abbrev TableFinish (l : ℕ) := Finish (Vector l) (hrQ 2 l) (2*l)

theorem table_advantage (c : TableBudget l n t Z) (b : TableFinish l) (big : 10 ≤ l)
    (one : 1 ≤ t) (pos : 0 < Z) (few : 32*s ≤ Z)
    {r : Table l → Ω} (proj : project (bits (hrN 2 l)) base r) (run : runs n base s u) :
    (positive l).ev (fun x => ind (u (r x))) -
      (negative l).ev (fun x => ind (u (r x))) ≤ 1/4 := by
  have live : 0 < Fintype.card (Vector l) := by
    rw [Fintype.card_fun,Fintype.card_fin,Fintype.card_fin]
    exact pow_pos (hrQ_pos 2 l) _
  have gap := advantage c b (by omega) pos live few (r ∘ padToN (hrN 2 l))
    (fun a h => padded one (proj a h)) run
  have h : (positive l).ev (fun x => ind (u (r x))) -
      (noise l).ev (fun x => ind (u (r x))) ≤ 1/8 := by
    rw [uniform_table l (fun x => u (r x))]
    exact gap
  have tiny : ((4:ℝ)^l)⁻¹ ≤ 1/8 := by
    rw [one_div]
    exact inv_anti₀ (by norm_num) ((by norm_num : (8:ℝ) ≤ 4^2).trans
      (pow_le_pow_right₀ (by norm_num) (by omega)))
  have le := clean_gap (g:=fun x => u (r x)) big
  linarith only [h,tiny,le]

end Knowing.Packing.Smaller
