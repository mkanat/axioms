import Knowing.PackedDigits
import Knowing.MaskedProduct
import Mathlib.Logic.Equiv.Fin.Basic

/-! # Two prescribed integers transpose the field array in row order -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

structure FieldPacking (K : Type) [Field K] (R : ℕ) where
  radix : ℕ
  p : ℕ
  repr : K → ℕ
  recover : ∀ x, (repr x : K) = x
  small : ∀ x, repr x < p

namespace FieldPacking

variable {K : Type} [Field K] {q s L R : ℕ} [NeZero R]

def Fits (P : FieldPacking K R) (s L : ℕ) :=
  s*L*(2*L-1)*(P.p*P.p) < P.radix ∧ P.radix^(3*(s*L)) ∣ R

def expand (x : Fin s → Fin L → K) (a j : ℕ) :=
  if ha : a < s then if hj : j < L then x ⟨a,ha⟩ ⟨j,hj⟩ else 0 else 0

def encode (P : FieldPacking K R) (τ : K) (x : Fin s → Fin L → K) :=
  residue R (packWave P.radix s L P.repr τ (expand x))

def key (P : FieldPacking K R) (τ : K) (s L : ℕ) :=
  residue R (waveMultiplier P.radix s L P.repr τ)

def decode (P : FieldPacking K R) (τ : K) (z : Fin R) (a : Fin s) (i : Fin L) :=
  τ^(i.val*i.val) * (atPlace P.radix (a.val+s*(L-1+i.val)) z.val : K)

theorem run_wave {P : FieldPacking K R} (ok : P.Fits s L) {τ : K}
    (nz : τ ≠ 0) (x : Fin s → Fin L → K) (a : Fin s) (i : Fin L) :
    P.decode τ (multBy R (P.key τ s L).val (P.encode τ x)) a i =
      ∑ j : Fin L, (τ^2)^(i.val*j.val)*x a j := by
  simp only [decode,multBy,residue,encode,key,Nat.mod_mul_mod,Nat.mul_mod_mod]
  rw [Nat.mul_comm (waveMultiplier ..),packed_transform P.repr P.recover P.small
    _ nz a.isLt i.isLt ok.1 ok.2]
  rw [← Fin.sum_univ_eq_sum_range (fun j => (τ^2)^(i.val*j)*expand x a.val j)]
  simp [expand,a.isLt]

def localRow (τ : K) (A : Fin q → Fin q → K) (j k : Fin q) :=
  (inverseRow ((τ^2)^q) (A k) j / (τ^2)^(j.val*k.val))/(q:K)

def firstWord (P : FieldPacking K R) (τ : K) (A : Fin q → Fin q → K) :=
  P.encode (τ^q)⁻¹ (localRow τ A)

def firstKey (P : FieldPacking K R) (τ : K) (q : ℕ) :=
  P.key (τ^q)⁻¹ q q

def columns (P : FieldPacking K R) (τ : K) (z : Fin R) (i j : Fin q) :=
  P.decode (τ^q)⁻¹ z j i

theorem run_first {P : FieldPacking K R} (ok : P.Fits q q) {τ : K}
    (nz : τ ≠ 0) (A : Fin q → Fin q → K) :
    P.columns τ (multBy R (P.firstKey τ q).val (P.firstWord τ A)) =
      columnStep (τ^2) A := by
  funext i j
  rw [columns,firstKey,firstWord,run_wave ok (inv_ne_zero (pow_ne_zero _ nz))]
  have eq : ((τ^q)⁻¹)^2 = ((τ^2)^q)⁻¹ := by rw [inv_pow,← pow_mul,← pow_mul,mul_comm q]
  simp only [eq,columnStep,inverseRow,localRow,inv_pow,div_eq_mul_inv,sum_mul]
  refine sum_congr rfl fun k _ => ?_
  rw [mul_comm i.val k.val,mul_sum]
  refine sum_congr rfl fun l _ => ?_
  ring

def flatten (A : Fin q → Fin q → K) (_a : Fin 1) (i : Fin (q*q)) :=
  A (finProdFinEquiv.symm i).1 (finProdFinEquiv.symm i).2

def lastWord (P : FieldPacking K R) (τ : K) (A : Fin q → Fin q → K) :=
  P.encode τ (flatten A)

def lastKey (P : FieldPacking K R) (τ : K) (q : ℕ) :=
  P.key τ 1 (q*q)

def finalRow (P : FieldPacking K R) (τ : K) (z : Fin R) (l k : Fin q) :=
  P.decode τ z (0 : Fin 1) (finProdFinEquiv (l,k))

theorem run_last {P : FieldPacking K R} (ok : P.Fits 1 (q*q)) {τ : K}
    (nz : τ ≠ 0) (A : Fin q → Fin q → K) :
    P.finalRow τ (multBy R (P.lastKey τ q).val (P.lastWord τ A)) =
      sequenceStep (τ^2) A := by
  funext l k
  rw [finalRow,lastKey,lastWord,run_wave ok nz,← Equiv.sum_comp
    (finProdFinEquiv : Fin q × Fin q ≃ Fin (q*q)),Fintype.sum_prod_type]
  refine sum_congr rfl fun i _ => sum_congr rfl fun j _ => ?_
  rw [flatten,Equiv.symm_apply_apply]
  change (τ^2)^((k.val+q*l.val)*(j.val+q*i.val)) * A i j =
    (τ^2)^((q*i.val+j.val)*(q*l.val+k.val))*A i j
  rw [add_comm k.val,add_comm j.val,mul_comm (_+_) (_+_)]

def repack (P : FieldPacking K R) (τ : K) (q : ℕ) (z : Fin R) :=
  P.lastWord τ (P.columns τ z : Fin q → Fin q → K)

theorem transpose_products [NeZero q] {P : FieldPacking K R} (ok : P.Fits q q)
    (big : P.Fits 1 (q*q)) {τ : K} (nz : τ ≠ 0) (root : IsPrimitiveRoot ((τ^2)^q) q)
    (pq : (q:K) ≠ 0) (A : Fin q → Fin q → K) :
    P.finalRow τ (multBy R (P.lastKey τ q).val (P.repack τ q
      (multBy R (P.firstKey τ q).val (P.firstWord τ A)))) = Function.swap A := by
  rw [repack,run_first ok nz,run_last big nz,two_transforms root pq]

omit [NeZero R] in
theorem two_fit [NeZero q] {P : FieldPacking K R}
    (big : 2*q^4*P.p^2 < P.radix) (enough : P.radix^(3*(q*q)) ∣ R) :
    P.Fits q q ∧ P.Fits 1 (q*q) := by
  have bound : q*q*(2*(q*q))*(P.p*P.p) < P.radix := by
    convert big using 1
    ring
  have grow := Nat.le_mul_of_pos_left q (NeZero.pos q)
  simp only [Fits,one_mul]
  exact ⟨⟨lt_of_le_of_lt (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (by omega))) bound,
    enough⟩,⟨lt_of_le_of_lt (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (by omega))) bound,
    enough⟩⟩

end FieldPacking

end Knowing.Routing
