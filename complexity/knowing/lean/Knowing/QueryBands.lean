import Knowing.ProbeCost

/-!
# Evaluating the small selector tables by queries at shorter lengths

Each circuit size band allows either a probe of a large table or an
adaptive simulation of at most M evaluations for each of 2^t witnesses.
The program may mix old and new questions.
-/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

variable {H I X G : Type} {S : I → Type} [∀ i, Fintype (S i)]
  {T : Table H I X S} {p : ℝ} {q i j M : ℕ}

inductive Reads {W : Type} (can : (W → Bool) → Prop) : ℕ → (W → G) → Prop where
  | stop (n : ℕ) (g : G) : Reads can n (fun _ => g)
  | ask {n : ℕ} {f : W → Bool} (available : can f)
      (g : Bool → W → G) (more : ∀ b, Reads can n (g b)) :
      Reads can (n+1) (fun w => g (f w) w)

theorem Reads.simulate {can : (World H S → Bool) → Prop} {v : World H S → G}
    (run : Reads can q v) (pos : 0 ≤ p) (cheap : ∀ f, can f → Charged T p f) :
    Charged T (q*p) v := by
  induction run with
  | stop n g => exact Charged.finish _ _ (by positivity)
  | @ask n f available g _ ih =>
    rw [Nat.cast_succ,add_mul,one_mul,add_comm]
    exact (cheap f available).bind _ ih

def Direct (T : Table H I X S) (a : ℕ) (f : World H S → Bool) :=
  (∃ b, f = fun _ => b) ∨
    ∃ i x, 2^a ≤ Fintype.card (S i) ∧ f = fun w => decide (T.value w i = x)

def unitCost (a : ℕ) := ((2:ℝ)^a)⁻¹

theorem unitCost_pos (a : ℕ) : 0 < unitCost a := by unfold unitCost; positivity

theorem unitCost_le (le : i ≤ j) : unitCost j ≤ unitCost i :=
  inv_anti₀ (by positivity : (0:ℝ) < 2^i) (pow_le_pow_right₀ (by norm_num) le)

theorem Direct.pay {f : World H S → Bool} (df : Direct T i f) : Charged T (unitCost i) f := by
  rcases df with ⟨b,rfl⟩|⟨a,x,h,rfl⟩
  · exact Charged.finish _ _ (unitCost_pos _).le
  have rate : 1 ≤ unitCost i * Fintype.card (S a) := by
    rw [unitCost,inv_mul_eq_div,one_le_div (by positivity)]
    exact_mod_cast h
  have u := Charged.test (T:=T) a x rate (Charged.finish 0 true le_rfl) (Charged.finish 0 false le_rfl)
  simp only [add_zero] at u
  convert u using 1
  funext w
  by_cases yes : T.value w a = x <;> simp [yes]

theorem budget (cap : M*2^(2*j) ≤ 2^i) :
    ((M*2^i:ℕ):ℝ) * unitCost (2*i) ≤ unitCost (2*j) := by
  rw [unitCost,unitCost,← div_eq_mul_inv,inv_eq_one_div,div_le_div_iff₀ (by positivity) (by positivity)]
  have cast : (M:ℝ) * 2^(2*j) ≤ 2^i := by exact_mod_cast cap
  rw [Nat.cast_mul,Nat.cast_pow,Nat.cast_ofNat,one_mul,two_mul i,pow_add,mul_right_comm]
  exact mul_le_mul_of_nonneg_right cast (by positivity)

/-- Band zero consists of direct probes or constants. Later bands can
evaluate any selector with at most 2^t possible assignments by inspecting
the underlying circuit and making queries in lower bands. -/
structure Bands (T : Table H I X S) (t : ℕ → ℕ) (M h : ℕ) where
  can : ℕ → (World H S → Bool) → Prop
  base : ∀ f, can 0 f → Direct T (2*t 0) f
  fits : ∀ i < h, M*2^(2*t (i+1)) ≤ 2^t i
  down : ∀ i < h, t (i+1) ≤ t i
  step : ∀ i < h, ∀ f, can (i+1) f → can i f ∨ Direct T (2*t (i+1)) f ∨
    Reads (can i) (M*2^t i) f

variable {h : ℕ} {t : ℕ → ℕ}

theorem Bands.cheap (A : Bands T t M h) (le : i ≤ h) :
    ∀ f, A.can i f → Charged T (unitCost (2*t i)) f := by
  induction i with
  | zero => exact fun f hf => (A.base f hf).pay
  | succ i ih =>
    specialize ih (by omega)
    intro f hf
    rcases A.step i le f hf with old|one|read
    · exact (ih _ old).raise (unitCost_le (Nat.mul_le_mul_left _ (A.down i le)))
    · exact one.pay
    · exact (read.simulate (unitCost_pos _).le ih).raise (budget (A.fits i le))

theorem Bands.run (A : Bands T t M h) {v : World H S → G}
    (r : Reads (A.can h) q v) : Charged T (q * unitCost (2*t h)) v :=
  r.simulate (unitCost_pos _).le (A.cheap le_rfl)

end Knowing.Layers
