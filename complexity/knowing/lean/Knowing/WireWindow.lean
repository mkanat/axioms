import Knowing.ChooseScale

/-! # Finding a scale with short lists and little uncovered fanout -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

variable {n L B r : ℕ} {q K A : ℝ} {p : Word → ℝ} {v : Board n}

/-- A band between H and U. The two bounds on the band charge different layers. -/
structure Window (v : Board n) (p : Word → ℝ) (B r L : ℕ) (q K : ℝ)
    (s : ℕ) (H U : Finset Word) : Prop where
  positive : 0 < s
  small : s ≤ B^r
  core : H.card ≤ s*L
  top : U.card ≤ s*L*B
  tail : ∑ i, (s:ℝ)*wt p (v i \ U) ≤ n * (1/128:ℝ)
  inputs : (r:ℝ) * (∑ i, ((v i ∩ (U \ H)).card:ℝ)) ≤ 8*(q*n)
  outputs : (r:ℝ) * wt p (U \ H) ≤ 8*K

theorem enough_tax (b : 2 ≤ B) (h : 0 < K) (pr : 0 < r) (pl : 0 < L)
    (eq : A = 64*K/(r*L)) (U : Finset Word) (j : ℕ)
    (le : (r:ℝ)*tax U p B A j ≤ 8*(2*K)) :
    (high U p B A j).card ≤ B^j*L := by
  have hr := (Nat.cast_pos (α:=ℝ)).mpr pr
  have hl := (Nat.cast_pos (α:=ℝ)).mpr pl
  have hb : (0:ℝ) < B := by exact_mod_cast (by omega : 0 < B)
  have e : (r:ℝ)*tax U p B A j =
      (64*K)*(high U p B A j).card/((B:ℝ)^j*L) := by
    unfold tax
    rw [eq]
    field_simp
  rw [e,div_le_iff₀ (by positivity)] at le
  have t : ((high U p B A j).card:ℝ) ≤ (B:ℝ)^j * L := by
    apply le_of_mul_le_mul_left _ h
    linarith [show 0 ≤ K * ((high U p B A j).card:ℝ) by positivity]
  exact_mod_cast t

theorem cheap_tail (b : 2 ≤ B) (pr : 0 < r) (pl : 0 < L)
    (eq : A = 64*K/(r*L)) (j : ℕ)
    (prod : 2^20*q*K ≤ (B:ℝ)*r^2*L)
    (le : (r:ℝ)*tailCost v p B A j ≤ 8*(2*A*(q*n))) :
    ∑ i, ((B^j:ℕ):ℝ)*wt p (v i \ high (sites v) p B A (j+1)) ≤ n * (1/128:ℝ) := by
  have hr := (Nat.cast_pos (α:=ℝ)).mpr pr
  have hl := (Nat.cast_pos (α:=ℝ)).mpr pl
  have hb : (0:ℝ) < B := by exact_mod_cast (by omega : 0 < B)
  apply le_of_mul_le_mul_left _ (mul_pos hr hb)
  rw [← mul_sum,Nat.cast_pow,← mul_assoc,mul_assoc (r:ℝ),← pow_succ',mul_assoc]
  unfold tailCost at le
  rw [← mul_sum] at le
  refine le.trans ?_
  rw [eq]
  field_simp
  nlinarith only [mul_le_mul_of_nonneg_right prod (Nat.cast_nonneg (α:=ℝ) n),
    show 0 ≤ (B:ℝ)*r^2*L*n by positivity]

theorem window_exists (b : 2 ≤ B) (pr : 0 < r) (pl : 0 < L) (pn : 0 < n)
    (pq : 0 < q) (pk : 0 < K) (pos : ∀ a, 0 ≤ p a)
    (ins : wires v ≤ q*n) (outs : wt p (sites v) ≤ K)
    (prod : 2^20*q*K ≤ (B:ℝ)*r^2*L) :
    ∃ s H U, Window v p B r L q K s H U := by
  let A : ℝ := 64*K/(r*L)
  have pa : 0 < A := by unfold A; positivity
  let Z := sites v
  have a := eight_average pr (tax Z p B A) (2*K) (by positivity)
    (by intro i; unfold tax; positivity)
    ((tax_sum b pa.le pos r).trans (by unfold Z; linarith))
  have c := eight_average pr (fun j => tax Z p B A (j+1)) (2*K) (by positivity)
    (by intro i; unfold tax; positivity)
    ((tax_next b pa.le pos r).trans (by unfold Z; linarith))
  have d := eight_average pr (tailCost v p B A) (2*A*(q*n)) (by positivity)
    (fun _ => sum_nonneg fun _ _ => mul_nonneg (by positivity)
      (sum_nonneg fun w _ => pos w))
    ((tail_total v b pa.le pos r).trans (mul_le_mul_of_nonneg_left ins (by positivity)))
  have e := eight_average pr (degreeCost v p B A) (q*n) (by positivity)
    (fun _ => sum_nonneg fun _ _ => Nat.cast_nonneg _)
    ((degree_total v b pa.le r).trans ins)
  have f := eight_average pr (fun j => wt p (band Z p B A j)) K pk
    (fun _ => sum_nonneg fun w _ => pos w) ((bands_sum b pa.le p pos r).trans outs)
  obtain ⟨j,hj,u,w,x,y,z⟩ := five_costs (by simpa using pr) a c d e f
  refine ⟨B^j,high Z p B A j,high Z p B A (j+1),⟨?_,?_,?_,?_,?_,?_,?_⟩⟩
  · exact pow_pos (by omega) _
  · exact Nat.pow_le_pow_right (by omega) (mem_range.mp hj).le
  · exact enough_tax b pk pr pl rfl Z j u
  · rw [mul_right_comm,← pow_succ]
    exact enough_tax b pk pr pl rfl Z (j+1) w
  · exact cheap_tail b pr pl rfl j prod x
  · exact y
  · exact z

end Knowing.Encoder
