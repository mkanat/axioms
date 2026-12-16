import Knowing.BlockScore

/-! # Cost of one change from a positive input to a negative input -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Matching
variable {V X I : Type} {s b : ℕ} {h : Graph V → ℕ} {c : Signal (Graph V)}
  {B : Set (Signal X)} {f : Signal X} {o : X} {δ : ℝ}

def level (h : Graph V → ℕ) (c : Signal (Graph V)) (j : ℕ) (x : Graph V) :=
  ind (j < h x + bit (c x))

theorem levels (low : ∀ x, h x < 2^b) (c : Signal (Graph V)) (x : Graph V) :
    ∑ j ∈ range (2^b), level h c j x = (h x : ℝ) + ind (c x) := by
  let k := h x + bit (c x)
  have le : k ≤ 2^b := (Nat.add_le_add_left (bit_le _) _).trans (low x)
  have cut : (range (2^b)).filter (fun j => j < k) = range k := by ext j; simp; omega
  have same (j) : level h c j x = if j < k then (1:ℝ) else 0 := by
    by_cases h : j < k <;> simp only [level,ind,k] at h ⊢ <;> simp [h]
  simp_rw [same]
  rw [sum_boole (fun j => j < k),cut,card_range]
  by_cases p : c x <;> simp [k,bit,p]

def error (s b : ℕ) (δ : ℝ) : ℝ :=
  (2:ℝ)^b * ((((b+1)*(s+1) : ℕ) : ℝ)+1) * δ

variable (D : Trial B f o δ) (nn : 0 ≤ δ)

include D in
theorem rise {r : (I → X) → Graph V} (wires : project (bundle I B) (inputs V) r)
    (inc : Increasing h) {x : I → X} {i : I} (fresh : x i = o) (z : X) :
    h (r x) ≤ h (r (put x i z)) := by
  apply inc
  intro u v a
  have ok := wires (fun g => g u v) (.inr ⟨u,v,fun _ => Iff.rfl⟩)
  have change : ∀ g ∈ bundle I B, g x → g (put x i z) := by
    rintro g (⟨p,rfl⟩|⟨j,w,hw,rfl⟩)
    · exact id
    change w (x j) → w (put x i z j)
    by_cases eq : j = i
    · rw [eq,fresh,put_hit]
      exact D.low _ hw z
    rw [put,ite_eq_right eq]
    exact id
  exact change _ ok a

include nn in
theorem advantage {a : X → Graph V} (proj : project B (inputs V) a)
    (low : ∀ x, h x < 2^b) (tests : Thresholds s b c h) :
    D.yes.ev (fun x => (h (a x) : ℝ)) + D.yes.ev (fun x => ind (c (a x))) ≤
    D.no.ev (fun x => (h (a x) : ℝ)) + D.no.ev (fun x => ind (c (a x))) + error s b δ := by
  let cost := ((((b+1)*(s+1) : ℕ) : ℝ)+1)*δ
  let g (j : ℕ) (x : X) := level h c j (a x)
  have per (j) (hj : j ∈ range (2^b)) : D.yes.ev (g j) ≤ D.no.ev (g j) + cost := by
    obtain ⟨t,bound,run⟩ := tests _ (mem_range.mp hj)
    have le : ((t:ℝ)+1)*δ ≤ cost :=
      mul_le_mul_of_nonneg_right (add_le_add_left (Nat.cast_le.mpr bound) _) nn
    exact (D.gap (run.restrict _ proj)).trans (add_le_add_right le _)
  have dist (p : Draw X) :
      ∑ j ∈ range (2^b), p.ev (g j) =
        p.ev (fun x => (h (a x) : ℝ)) + p.ev (fun x => ind (c (a x))) := by
    rw [← p.sums]
    simp only [g,levels low c,p.add]
  have total := sum_le_sum per
  rw [sum_add_distrib,dist,dist,sum_const,card_range,nsmul_eq_mul] at total
  simpa only [Nat.cast_pow,Nat.cast_ofNat,cost,error,mul_assoc] using total


include nn in
theorem score_upper {r : (I → X) → Graph V} (wires : project (bundle I B) (inputs V) r)
    (inc : Increasing h) (low : ∀ x, h x < 2^b) (tests : Thresholds s b c h)
    {order : List I} (unique : order.Nodup) {x : I → X} (unused : ∀ i ∈ order, x i = o) :
    (h (r x) : ℝ) + score D order x (fun y => ind (c (r y))) ≤
      (2:ℝ)^b - 1 + order.length * error s b δ := by
  induction order generalizing x with
  | nil =>
    have le : (h (r x) : ℝ) + 1 ≤ (2:ℝ)^b := by exact_mod_cast low (r x)
    simp only [score,List.length_nil,Nat.cast_zero,zero_mul,add_zero]
    linarith
  | cons i order ih =>
    obtain ⟨new,rest⟩ := List.nodup_cons.mp unique
    let g (y : I → X) := ind (c (r y))
    let H (z : X) : ℝ := h (r (put x i z))
    let C (z : X) := g (put x i z)
    let S (z : X) := score D order (put x i z) g
    have now : (h (r x) : ℝ) ≤ D.yes.ev H :=
      D.yes.lower fun z => Nat.cast_le.mpr (rise D wires inc (unused i (by simp)) _)
    have proj : project B (inputs V) (fun z => r (put x i z)) :=
      fun a ha => put_legal x i D.fixed _ (wires a ha)
    have step : D.yes.ev H + D.yes.ev C ≤ D.no.ev H + D.no.ev C + error s b δ :=
      advantage D nn proj low tests
    have fut : D.no.ev H + D.no.ev S ≤ (2:ℝ)^b - 1 + order.length * error s b δ := by
      rw [← Draw.add]
      apply Draw.upper
      intro z
      apply ih rest
      intro j mem
      have diff : j ≠ i := by rintro rfl; contradiction
      rw [put,ite_eq_right diff,unused j (by simp [mem])]
    rw [score,List.length_cons,Nat.cast_add,Nat.cast_one]
    change (h (r x) : ℝ) + (D.yes.ev C - D.no.ev C + D.no.ev S) ≤ _
    linarith only [now,step,fut]

end Knowing.Packing
