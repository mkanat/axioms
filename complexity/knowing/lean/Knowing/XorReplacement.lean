import Knowing.LayerProfile
import Knowing.ShortInputs
import Knowing.ShortOutputs

/-! # Replacing noisy adaptive encoders with exact XOR encoders -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash Batch SparseParity Feedback
variable {n t g : ℕ} {q K : ℝ}

/-- The replacement may change the code. Both new wire bounds hold in the
worst case, including at coordinates of atypical degree in the old circuit. -/
def CanEncode (n : ℕ) (q K : ℝ) :=
  ∃ (v : Board n) (w : Fin (32*(n+1)) → Finset Word),
    (∀ i, ((v i).card:ℝ) ≤ q) ∧ (∀ j, ((w j).card:ℝ) ≤ K) ∧
    Computes v w (middleXor v) (encode v w) ∧ Distance (encode v w) 1 ∧
    BiasedAtMost 2 (sheet v w)

theorem can_encode {a b : ℕ} (good : Balanced n a b) (ha : (a:ℝ) ≤ q) (hb : (b:ℝ) ≤ K) :
    CanEncode n q K := by
  obtain ⟨v,w,few,short,bias⟩ := good
  exact ⟨v,w,fun i => (Nat.cast_le.mpr (few i)).trans ha,
    fun j => (Nat.cast_le.mpr (short j)).trans hb,xor_computes v w,xor_distance bias,bias⟩

theorem Profile.build (hn : 2 ≤ n) (h : Profile n q K t g) :
    CanEncode n (2^41*q) (2^41*K) := by
  obtain ⟨ht,hg,fit,hq,hk,either⟩ := h
  have t1 : (1:ℝ) ≤ t := by exact_mod_cast ht
  have t2 : (t:ℝ) ≤ (t:ℝ)^2 := by nlinarith
  have g0 : (0:ℝ) ≤ (g:ℝ)^2 := sq_nonneg _
  have u := mul_le_mul_of_nonneg_left t1 g0
  have w := mul_le_mul_of_nonneg_left t2 g0
  rcases either with bound|bound
  · apply can_encode (input_code hg (by positivity) hn fit)
    · push_cast
      linarith only [hq,t2,t1]
    · push_cast
      linarith only [bound,u,g0]
  apply can_encode (output_code hg (by positivity) hn fit)
  · push_cast
    linarith only [bound,w,u,g0]
  · push_cast
    linarith only [hk,t1]

theorem from_necessary (hn : 2 ≤ n) (hq : 1 ≤ q) (hk : 1 ≤ K)
    (ok : Necessary n q K) : CanEncode n (2^41*q) (2^41*K) := by
  obtain ⟨_,_,h⟩ := profile_exists hq hk ok
  exact h.build hn

theorem replace_adaptive {J H : Type} [Fintype J] [Fintype H] [Nonempty J] [Nonempty H]
    {v : Board n} {M : Bits n → Word → Bool} {Y : Bits n → J → Bool}
    (trees : J × H → Reader)
    (localBit : ∀ x y a, (∀ i, a ∈ v i → (i ∈ x ↔ i ∈ y)) → M x a = M y a)
    (dist : Distance Y 1)
    (smallErr : avg (loss (target H Y) (output M trees)) ≤ 1/64)
    (hn : 2 ≤ n) (hq : 1 ≤ q) (hk : 1 ≤ K)
    (ins : wires v ≤ q*n) (outs : avg (reads (observed M trees)) ≤ K) :
    CanEncode n (2^41*q) (2^41*K) := by
  apply from_necessary hn hq hk
  intro b r hb hr size prod
  simpa only [one_mul] using adaptive_lower trees localBit (by norm_num : (0:ℝ) < 1)
    dist (by simpa only [one_mul] using smallErr) hb hr size (by linarith : 0 < q)
    (by linarith : 0 < K) ins outs (by simpa only [one_mul] using prod)

theorem replace_boolean {J : Type} [Fintype J] [Nonempty J]
    {v : Board n} {M : Bits n → Word → Bool} {Y : Bits n → J → Bool} {w : J → Finset Word}
    (c : Computes v w M Y) (dist : Distance Y 1)
    (hn : 2 ≤ n) (hq : 1 ≤ q) (hk : 1 ≤ K)
    (ins : wires v ≤ q*n) (outs : outWires w ≤ K*Fintype.card J) :
    CanEncode n (2^41*q) (2^41*K) := by
  apply from_necessary hn hq hk
  intro b r hb hr size prod
  have h := boolean_lower c (by norm_num : (0:ℝ) < 1) dist hb hr size
    (by linarith : 0 < q) (by linarith : 0 < K) ins outs (by simpa only [one_mul] using prod)
  rw [one_mul] at h
  exact ⟨h.1,by linarith [h.2]⟩


/-- An immediate product law in the logarithmic-output regime. -/
theorem Necessary.product {r : ℕ} (ok : Necessary n q K) (h : 0 < r)
    (size : 2^(32*r) ≤ n) : (r:ℝ)^3 < 32768*(q*K) := by
  by_cases low : 2^20*q*K ≤ (2:ℝ)^4*r^2*(4*r)
  · obtain ⟨a,b⟩ := ok 4 r (by decide) h (by rwa [← mul_assoc]) low
    have e := mul_lt_mul_of_pos_right a (Nat.cast_pos.mpr h : (0:ℝ) < r)
    have k := mul_le_mul_of_nonneg_left b.le (le_trans (sq_nonneg _) a.le)
    linarith
  push Not at low
  linarith [show 0 < (r:ℝ)^3 by positivity]

/-- Keep t and g explicit so that a single numerical threshold can be checked
in both directions without taking real logarithms. -/
theorem threshold (hn : 2 ≤ n) (ht : 0 < t) (hg : 2 ≤ g)
    (tq : (t:ℝ)^2 ≤ q) (tk : (t:ℝ) ≤ K)
    (cap : q < 4*(t:ℝ)^2 ∨ K < 2*(t:ℝ))
    (lo : q*K ≤ (g:ℝ)^2*(t:ℝ)^3) (hi : (g:ℝ)^2*(t:ℝ)^3 ≤ 4*(q*K)) :
    (Necessary n q K → n ≤ g^(32768*t)) ∧
    (n ≤ g^(32768*t) → CanEncode n (2^41*q) (2^41*K)) := by
  exact ⟨fun ok => dimensions ok ht hg cap lo,fun size =>
    (profile_of_range ht hg tq tk cap hi size).build hn⟩

end Knowing.Encoder
