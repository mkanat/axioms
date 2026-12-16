import Knowing.ProductSlope
import Mathlib.Data.Nat.ModEq
import Mathlib.Data.Nat.Prime.Basic

/-! # How many different product windows survive? -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {m D t R M U Z : ℕ}

private theorem split_mass {X : Type} (S : Finset X) (f a : X → ℕ)
    (tag : ∀ x, a x < Z) (inj : ∀ x y, f x = f y → a x = a y → x = y) :
    S.card ≤ (S.image f).card * Z := by
  rw [← card_range Z,← card_product]
  exact card_le_card_of_injOn (fun x => (f x,a x))
    (fun x hx => mem_product.mpr ⟨mem_image_of_mem _ hx,mem_range.mpr (tag x)⟩)
    fun x _ y _ e => inj x y (congrArg Prod.fst e) (congrArg Prod.snd e)

theorem low_fibers (A : ℕ) (S : Finset (Fin (2^m)))
    (no : ¬ 2^D ∣ t) :
    S.card ≤ (S.image (fun i => (A+t*i.val) % (2^m))).card * 2^D := by
  let g := Nat.gcd (2^m) t
  let R := 2^m
  have pos : 0 < R := Nat.two_pow_pos _
  have dvd : g ∣ 2^m := Nat.gcd_dvd_left _ _
  have rg : R / g * g = R := Nat.div_mul_cancel dvd
  have ge : 0 < R/g := Nat.pos_of_ne_zero (fun e => by rw [e,zero_mul] at rg; omega)
  have small : g ≤ 2^D := by
    obtain ⟨k,_,eq⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp dvd
    by_cases l : k ≤ D
    · rw [eq]; exact Nat.pow_le_pow_right (by decide) l
    exact (no ((pow_dvd_pow 2 (le_of_not_ge l)).trans (eq ▸
      (show g ∣ t from Nat.gcd_dvd_right _ _)))).elim
  refine split_mass S _ (fun i => i.val / (R/g)) ?_ ?_
  · intro i
    apply lt_of_lt_of_le _ small
    rw [Nat.div_lt_iff_lt_mul ge,Nat.mul_comm,rg]
    exact i.isLt
  · intro i j h k
    have eq : A+t*i.val ≡ A+t*j.val [MOD R] := h
    have e : i.val % (R/g) = j.val % (R/g) :=
      (Nat.ModEq.add_left_cancel' A eq).cancel_left_div_gcd pos
    apply Fin.ext
    calc
      _ = i.val%(R/g) + R/g*(i.val/(R/g)) := (Nat.mod_add_div ..).symm
      _ = _ := by rw [e,k,Nat.mod_add_div]

private theorem high_gap (A : ℕ) (pos : 0 < U) (pM : 0 < M)
    (near : t ≤ M) (step : M ≤ t*Z)
    {i j : Fin R} (lt : i < j) (tag : i.val ≡ j.val [MOD Z]) :
    (A + U*(t*i.val)) / (U*M) % R ≠ (A + U*(t*j.val)) / (U*M) % R := by
  have p := Nat.mul_pos pos pM
  have span : (A + U*(t*i.val)) / (U*M) + 1 ≤ (A + U*(t*j.val)) / (U*M) := by
    have le := tag.add_le_of_lt lt
    have w : t*i.val + M ≤ t*j.val := by nlinarith
    have h : A+U*(t*i.val) + U*M*1 ≤ A+U*(t*j.val) := by
      nlinarith
    simpa only [Nat.add_mul_div_left _ _ p] using Nat.div_le_div_right (c:=U*M) h
  have gap : (A + U*(t*j.val)) / (U*M) ≤ (A + U*(t*i.val)) / (U*M) + (R-1) := by
    have w : t*j.val ≤ t*i.val + M*(R-1) :=
      (Nat.mul_le_mul near (show j.val ≤ R-1 by omega)).trans (by omega)
    have h : A+U*(t*j.val) ≤ A+U*(t*i.val) + U*M*(R-1) := by nlinarith
    simpa only [Nat.add_mul_div_left _ _ p] using Nat.div_le_div_right (c:=U*M) h
  intro eq
  have le := Nat.ModEq.add_le_of_lt (m:=R) eq (show (A + U*(t*i.val)) / (U*M) <
    (A + U*(t*j.val)) / (U*M) from span)
  omega

theorem high_fibers (A : ℕ) (S : Finset (Fin R))
    (pos : 0 < U) (pM : 0 < M) (near : t ≤ M) (step : M ≤ t*Z) :
    S.card ≤ (S.image (fun i => (A+U*(t*i.val))/(U*M)%R)).card * Z := by
  have pZ : 0 < Z := Nat.pos_of_ne_zero fun e => by rw [e,mul_zero] at step; omega
  refine split_mass S _ (fun i => i.val % Z) (fun _ => Nat.mod_lt _ pZ) ?_
  intro i j eq d
  rcases lt_trichotomy i j with lo|hi|hi
  · exact (high_gap A pos pM near step lo d eq).elim
  · exact hi
  · exact (high_gap A pos pM near step hi d.symm eq.symm).elim

end Knowing.Routing
