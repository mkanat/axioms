import Knowing.GainStep
import Knowing.TableDraw

/-! # A quantitative bound for randomized CLIQUE circuits with two-sided error -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Matching Cslib.Circuits.Monotone.RealWPluck

abbrev Strategy (n : ℕ) := Draw (Signal (Graph (Fin n)))

def limited {n : ℕ} (R : Strategy n) (s b : ℕ) :=
  ∀ z, ∃ t ≤ s, ∃ a ≤ b, Circuit (inputs (Fin n)) t a (R.val z)

def acceptance {n : ℕ} (R : Strategy n) (G : Graph (Fin n)) :=
  R.ev (fun c => ind (c G))

def solvesRandom (n k s b : ℕ) (u v : ℝ) :=
  ∃ R : Strategy n, limited R s b ∧ ∀ G, simple G →
    (clique k G → u ≤ acceptance R G) ∧ (¬clique k G → acceptance R G ≤ v)

variable {X I : Type} {n k s b t a l : ℕ}
  {B : Set (Signal X)} {f : Signal X} {o : X} {δ u v : ℝ}
  (D : Trial B f o δ) (nn : 0 ≤ δ)

theorem error_mono (nn : 0 ≤ δ) (size : t ≤ s) (less : a ≤ b) :
    error t a δ ≤ error s b δ := by
  unfold error
  gcongr
  norm_num

include nn in
theorem distribution_bound {r : (I → X) → Graph (Fin n)}
    (wires : project (bundle I B) (inputs _) r) {order : List I} (unique : order.Nodup)
    {R : Strategy n} (budget : limited R s b) :
    score D order (fun _ => o) (fun y => acceptance R (r y)) ≤
      (2:ℝ)^b - 1 + order.length * error s b δ := by
  unfold acceptance
  rw [interchange D order (fun _ => o) (fun c y => ind (c (r y))) R]
  apply Draw.upper
  intro z
  obtain ⟨t,ht,a,ha,A,run,hc⟩ := budget z
  obtain ⟨h,inc,low,tests⟩ := transcript run hc
  have bound := score_upper D nn wires inc low tests unique (x:=fun _ => o) (fun _ _ => rfl)
  apply le_trans ((le_add_of_nonneg_left (by positivity)).trans bound)
  exact add_le_add (sub_le_sub_right (pow_le_pow_right₀ (by norm_num : (1:ℝ) ≤ 2) ha) 1)
    (mul_le_mul_of_nonneg_left (error_mono nn ht ha) (by positivity))

include D nn in
theorem many_random [Fintype I] (e : embeds n k (bundle I B) (copies I f))
    (win : solvesRandom n k s b u v) :
    Fintype.card I * (u - v) ≤ (2:ℝ)^b - 1 + Fintype.card I * error s b δ := by
  obtain ⟨r,wires,good,ok⟩ := e
  obtain ⟨R,budget,works⟩ := win
  let order := (univ : Finset I).toList
  have count : order.length = Fintype.card I := by simp [order]
  rw [← count]
  have no : ¬ copies I f (fun _ => o) := by simp [copies,D.base]
  apply le_trans _ (distribution_bound D nn wires (show order.Nodup from nodup_toList _) budget)
  exact score_lower D order no
    (fun y h => (works _ (good y)).1 ((ok y).mpr h))
    (fun y h => (works _ (good y)).2 (mt (ok y).mp h))

theorem random_bound (big : 10 ≤ l) (roles : 7 * hrQ 2 l ≤ k)
    (room : 2^extra (hrBits 2 l) (sideLength l) ≤ n-k)
    (win : solvesRandom n k s b u v) :
    ∃ m : ℕ, (n-k)^2 ≤ 256 * (hrQ 2 l)^2 * m ∧
      m * (u-v) ≤ (2:ℝ)^b - 1 + m * error s b ((4:ℝ)^l)⁻¹ := by
  obtain ⟨I,inst,h,lower⟩ := enough_blocks big roles room
  exact ⟨_,lower,many_random (hardTrial l big) (by positivity) h win⟩


theorem random_trade {z : ℕ} (big : 10 ≤ l) (roles : 7 * hrQ 2 l ≤ k)
    (room : 2^extra (hrBits 2 l) (sideLength l) ≤ n-k)
    (win : solvesRandom n k s b u v) (gap : 1 ≤ (z:ℝ)*(u-v))
    (tiny : 2*z*2^b*((b+1)*(s+1)+1) ≤ 4^l) :
    (n-k)^2 < 512*z*(hrQ 2 l)^2*2^b := by
  obtain ⟨m,count,price⟩ := random_bound big roles room win
  have zp : 0 < (z:ℝ) := by
    by_contra! bad
    have ez : (z:ℝ) = 0 := le_antisymm bad (by positivity)
    rw [ez,zero_mul] at gap
    norm_num at gap
  have es : 2*z*error s b ((4:ℝ)^l)⁻¹ ≤ 1 := by
    have h : (2:ℝ)*z*2^b*((((b+1)*(s+1) : ℕ) : ℝ)+1) ≤ 4^l := by exact_mod_cast tiny
    unfold error
    rw [← mul_assoc,← mul_assoc,← div_eq_mul_inv,div_le_one (by positivity)]
    exact h
  have lt : (m:ℝ) < 2*z*2^b := by
    have t := mul_le_mul_of_nonneg_left price (show (0:ℝ) ≤ 2*z by positivity)
    have r := mul_le_mul_of_nonneg_left es (show (0:ℝ) ≤ m by positivity)
    have y := mul_le_mul_of_nonneg_left gap (show (0:ℝ) ≤ m by positivity)
    linarith only [t,r,y,zp]
  have lt' : m < 2*z*2^b := by exact_mod_cast lt
  exact count.trans_lt ((Nat.mul_lt_mul_of_pos_left lt' (show 0 < 256*(hrQ 2 l)^2 by
    have := hrQ_pos 2 l
    positivity)).trans_eq (by ring))

end Knowing.Packing
