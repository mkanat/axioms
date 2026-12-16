import Knowing.Incidence
import Mathlib.Algebra.Polynomial.Coeff

/-! # A coefficient of a positive two-clause formula over any commutative ring

The two independent sets of input wires are u and 1-y. The multilinear
expression is evaluated on the Boolean cube before the polynomial substitution.
-/

noncomputable section
namespace Knowing.Lift
open Finset Polynomial
variable {V E R : Type} [DecidableEq V] [DecidableEq E] [CommRing R]
    (h : E → Finset V)

def term (u : V → R) (y : E → R) (S T : Finset E) : R :=
  (-1 : R) ^ (S \ T).card * (∏ e ∈ S, y e) * ∏ v ∈ T.biUnion h, u v

variable [Fintype E]

/-- Each summand uses distinct variables even when bundles intersect. -/
def flat (u : V → R) (y : E → R) : R :=
  ∑ S ∈ (univ : Finset E).powerset, ∑ T ∈ S.powerset, term h u y S T

theorem cube (u : V → Bool) (y : E → R) :
    flat h (fun v => if u v then 1 else 0) y =
      ∏ e, (1 + y e * ((∏ v ∈ h e, if u v then 1 else 0) + (-1 : R))) := by
  rw [flat, prod_one_add]
  apply sum_congr rfl
  intro S _
  rw [prod_mul_distrib, prod_add, Finset.mul_sum]
  apply sum_congr rfl
  intro T _
  have bit : (∏ v ∈ T.biUnion h, if u v then (1 : R) else 0) =
      ∏ e ∈ T, ∏ v ∈ h e, if u v then (1 : R) else 0 := by
    simp only [Finset.prod_boole]
    congr 1
    simp [Finset.mem_biUnion]
    grind
  rw [term, bit, prod_const, mul_assoc, mul_comm ((-1 : R) ^ _), mul_assoc]

/-- The allowed positive inputs are u and x. All negative inputs are free. -/
theorem positive (u : V → Bool) (x : E → Bool) :
    flat h (fun v => if u v then (1:R) else 0) (fun e => if x e then 0 else 1) =
      if ∀ e, ∀ v ∈ h e, u v = true ∨ x e = true then 1 else 0 := by
  rw [cube]
  have q := Finset.prod_boole (M₀ := R) (p := fun e => ∀ v ∈ h e, u v = true ∨ x e = true) (s := univ)
  simp only [Finset.mem_univ, forall_const] at q
  rw [← q]
  apply prod_congr rfl
  intro e _
  by_cases he : x e = true <;> simp [he, Finset.prod_boole]

variable [Fintype V]

def slice (w : E → R) : Polynomial (Polynomial R) :=
  flat h (fun _ => X) (fun e => C (C (w e) * X ^ (h e).card))

omit [Fintype E] in
theorem term_coeff (hne : ∀ e, (h e).Nonempty) (w : E → R)
    (S T : Finset E) (ht : T ⊆ S) :
    (((term h (fun _ => X) (fun e => C (C (w e) * X ^ (h e).card)) S T).coeff
      (Fintype.card V)).coeff (Fintype.card V)) =
        if T = S ∧ Exact h S then ∏ e ∈ S, w e else 0 := by
  rw [term, ← map_prod, prod_mul_distrib, ← map_prod, prod_pow_eq_pow_sum, prod_const]
  have lift : (-1 : Polynomial (Polynomial R)) ^ (S \ T).card =
      C (C ((-1 : R) ^ (S \ T).card)) := by simp
  rw [lift, ← C_mul, ← mul_assoc, ← C_mul, coeff_C_mul_X_pow]
  have degrees : Fintype.card V = (T.biUnion h).card ∧
      Fintype.card V = (∑ e ∈ S, (h e).card) ↔ T = S ∧ Exact h S :=
    (and_congr eq_comm eq_comm).trans (full_degrees h hne S T ht)
  simp only [← degrees]
  split
  next heta =>
    rw [coeff_C_mul_X_pow]
    split
    next hsum =>
      have eq := (degrees.mp ⟨heta, hsum⟩).1
      subst T
      rw [ite_eq_left (And.intro heta hsum)]
      simp
    next hsum => simp [hsum]
  next heta => simp [heta]

theorem extract (hne : ∀ e, (h e).Nonempty) (w : E → R) :
    ((slice h w).coeff (Fintype.card V)).coeff (Fintype.card V) =
      ∑ S ∈ (univ : Finset E).powerset, if Exact h S then ∏ e ∈ S, w e else 0 := by
  simp only [slice, flat, finsetSum_coeff]
  apply sum_congr rfl
  intro S _
  rw [sum_eq_single S]
  · rw [term_coeff h hne w S S (Subset.refl S)]
    simp
  · intro T ht hne'
    rw [term_coeff h hne w S T (mem_powerset.mp ht)]
    simp [hne']
  · simp

end Knowing.Lift
