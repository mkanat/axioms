import Knowing.Multiplicity

/-! # Certificates after several independent rounds of adding random cells -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {X : Type} [Fintype X] [DecidableEq X] {p δ R : ℝ} {h : ℕ}

def mix (p q : ℝ) := p+q-p*q

omit [Fintype X] in
theorem combine_samples (S : Finset X) (p q : ℝ) (f : Finset X → ℝ) :
    bernExpect S p (fun A => bernExpect S q (fun B => f (A ∪ B))) =
      bernExpect S (mix p q) f := by
  induction S using Finset.induction generalizing f with
  | empty => simp
  | @insert x s hx ih =>
    rw [bernExpect_insert hx,bernExpect_insert hx (mix p q)]
    simp_rw [bernExpect_insert hx,insert_union,union_insert,insert_idem,
      bernExpect_add,bernExpect_mul_const]
    rw [ih f,ih (fun T => f (insert x T))]
    unfold mix
    ring

def rate (p : ℝ) : ℕ → ℝ
  | 0 => 0
  | i+1 => mix p (rate p i)

theorem rate_le (p0 : 0 ≤ p) (p1 : p ≤ 1) (h : ℕ) :
    0 ≤ rate p h ∧ rate p h ≤ 1 ∧ rate p h ≤ h * p := by
  induction h with
  | zero => simp [rate]
  | succ h ih =>
    rw [rate,mix,Nat.cast_succ]
    obtain ⟨a,b,c⟩ := ih
    exact ⟨by nlinarith,by nlinarith,by nlinarith⟩

abbrev Test (X : Type) := Finset X → Prop

def miss (p : ℝ) (f : Test X) (T : Finset X) :=
  bernProb univ p fun Y => ¬f (T ∪ Y)

def force (p : ℝ) (h : ℕ) (e : ℝ) (f : Test X) (T : Finset X) :=
  miss (rate p h) f T ≤ e

theorem next_miss (p : ℝ) (h : ℕ) (f : Test X) (T : Finset X) :
    miss (rate p (h+1)) f T =
      bernExpect univ p (fun Y => miss (rate p h) f (T ∪ Y)) := by
  unfold miss bernProb
  rw [rate,← combine_samples]
  refine bernExpect_congr fun Y _ => bernExpect_congr fun Z _ => ?_
  by_cases t : f (T ∪ (Y ∪ Z)) <;> simp [union_assoc,t]

theorem extend_force {e : ℝ} {f g : Test X} {T W : Finset X}
    (p0 : 0 ≤ p) (p1 : p ≤ 1) (trig : force p h e f T)
    (rel : ∀ Y, f (T ∪ Y) → g (W ∪ Y)) :
    force p h e g W := by
  apply le_trans _ trig
  obtain ⟨a,b,_⟩ := rate_le p0 p1 h
  exact bernProb_mono a b (fun Y _ => mt (rel Y))

theorem triggered {e : ℝ} {f : Test X} {T : Finset X}
    (e0 : 0 ≤ e)
    (ok : ∀ Y, f (T ∪ Y)) : force p h e f T := by
  have a : (fun Y => ¬ f (T ∪ Y)) = (fun _ => False) := by
    funext Y
    simp [ok Y]
  unfold force miss
  rw [a,bernProb_false]
  exact e0


open Cslib.Circuits.Monotone.RealWPluck

structure Noise (D : ℕ) where
  p : ℝ
  eps : ℝ
  R : ℕ
  pos : 0 < p
  one : p ≤ 1
  tiny : 0 < eps
  scale : 0 < R
  spread : 6 * ((Nat.log 2 (Nat.ceil (1 / eps) * D) + 1 : ℕ) : ℝ) / p ≤ R

variable {D : ℕ} (a : Noise D) {T : Finset X} {f : Test X} {e : ℝ}

theorem add_noise (e0 : 0 ≤ e) (hit : Finset X → Prop)
    (likely : 1 - a.eps < bernProb univ a.p hit)
    (good : ∀ Y, hit Y → force a.p h e f (T ∪ Y)) :
    force a.p (h+1) (e+a.eps) f T := by
  unfold force
  rw [next_miss]
  have bound : ∀ Y, miss (rate a.p h) f (T ∪ Y) ≤ e + ind (¬hit Y) := by
    intro Y
    by_cases yes : hit Y
    · simpa only [ind_false (not_not.mpr yes),add_zero] using
        (show miss (rate a.p h) f (T ∪ Y) ≤ e from good Y yes)
    rw [ind_true yes]
    have r := rate_le a.pos.le a.one h
    exact (bernProb_le_one _ r.1 r.2.1 _).trans (by simpa using e0)
  apply le_trans (bernExpect_le_bernExpect a.pos.le a.one (fun Y _ => bound Y))
  rw [bernExpect_add univ a.p (fun _ => e) (fun Y => ind (¬hit Y)),bernExpect_const]
  apply add_le_add_right
  change bernProb univ a.p (fun Y => ¬hit Y) ≤ a.eps
  rw [bernProb_compl]
  linarith

theorem peak.force {H : Finset (Finset X)}
    (max : peak a.R H T) (ne : H.Nonempty)
    (size : ∀ W ∈ H, W.card ≤ D) (mon : Monotone f) (e0 : 0 ≤ e)
    (valid : ∀ W ∈ H, force a.p h e f W) :
    force a.p (h+1) (e+a.eps) f T := by
  have cap := max.spread a.scale ne size
  refine add_noise a e0 _ (lemma0_spread_eps a.pos a.one a.tiny cap a.spread) ?_
  rintro Y ⟨U,hU,sub⟩
  obtain ⟨W,hW,rfl⟩ := mem_image.mp hU
  have whole : W ⊆ T ∪ Y := by
    intro i hi
    by_cases hm : i ∈ T
    · exact mem_union_left _ hm
    exact mem_union_right _ (sub (mem_sdiff.mpr ⟨hi,hm⟩))
  exact extend_force a.pos.le a.one (valid W (mem_filter.mp hW).1)
    (fun _ => mon (union_subset_union whole Subset.rfl))

end Knowing.Packing.Smaller
