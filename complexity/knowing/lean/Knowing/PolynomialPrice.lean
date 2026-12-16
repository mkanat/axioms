import Knowing.WordShift

/-! # Price inequalities for polynomial evaluators with false positives -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Polynomial WindowOracle Real

variable {n m k T R Q G b q B d L h u A : ℕ} {p : ℤ[X]} {D W : ℝ}

def SlideSupply [NeZero n] (C : Finset (Fin n → Bool))
    (s : Fin q → Fin n) (rel : Fin q → DigitTable (2^m)) (D W : ℝ) (A : ℕ) :=
  ∃ dist : Fin n → Fin n → ℝ, SmallBalls dist D A ∧
    ∀ i a p r U, PartialMatch (pinned C
      (matchedList (shiftLists (s i) (rel i)) (rot (s i)) a) (rot (s i)) p r)
        (rot (s i)) U → ∃ H : Price (fun j => dist j (rot (s i) j)), H.value U ≤ W

/-- One copied evaluator topology, a code stable under the chosen
row shifts, and the same placement for every setting of the tables. -/
theorem polynomial_shift_bound [NeZero n] {Y : WindowOracle (2^m)}
    {C : Finset (Fin n → Bool)}
    (sample : Y.Sample p T B k Q G) (pad : 2*n ≤ m) (step : 0 < h) (fits : h*q ≤ n)
    (stable : ∀ t : Fin q, Preserves C (off h n t))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (room : list_room n d u L (2^m * 2^m) C.card G (mass (2^m) Q k * 3))
    (hl : 0 < L) (hp : 0 < D)
    (supply : ∀ rel : Fin q → DigitTable (2^m),
      (∀ t, Y.Constructed p T B k (shiftKey m (residue n (h*t.val))) (rel t)) →
      SlideSupply C (fun t : Fin q => residue n (h*t.val)) rel D W A) :
    D * (q*log L - n*A*log 2) ≤ q*W := by
  let s (t : Fin q) := residue n (h*t.val)
  choose rel built ok using fun t : Fin q => sampled_shift sample pad (s t)
  have enough : list_room (Fintype.card (Fin n)) d u L
      (Fintype.card (Schedule m)) C.card G (mass (2^m) Q k * 3) := by
    simpa only [Schedule,Fintype.card_fin] using room
  choose a pin pin' U matched using fun t : Fin q =>
    clean_matching (ok t) (stable t) apart enough
  obtain ⟨dist,balls,cover⟩ := supply rel built
  have cost := destinations hp (no_repeat step fits) balls (A:=U)
    (fun t => card_pos.mp (hl.trans_le (matched t).1))
    (fun t => cover t (a t) (pin t) (pin' t) _ (matched t).2)
  have low : q*log L ≤ ∑ t, log (U t).card := by
    simpa using sum_le_sum (s:=univ) fun t _ =>
      log_le_log (Nat.cast_pos.mpr hl) (Nat.cast_le.mpr (matched t).1)
  rw [Fintype.card_fin,Fintype.card_fin] at cost
  exact le_trans (mul_le_mul_of_nonneg_left (sub_le_sub low le_rfl) hp.le) cost

/-- The same hypotheses about the evaluator give a row-transposition
lower bound. No intermediate success set is promised in advance. -/
theorem polynomial_row_bound [NeZero R] [NeZero q] [NeZero b] {Y : WindowOracle R}
    {K : Type} [Field K] {P : FieldPacking K R} {τ : K}
    {write : (Fin b → Bool) → K} {read : K → Fin b → Bool}
    {C : Finset (Grid q b → Bool)}
    (sample : Y.Sample p T B k Q G)
    (radix : 2*q^4*P.p^2 < P.radix) (digits : P.radix^(3*(q*q)) ∣ R)
    (nz : τ ≠ 0) (root : IsPrimitiveRoot ((τ^2)^q) q) (pq : (q:K) ≠ 0)
    (inv : Function.LeftInverse read write)
    (stable : Preserves C (transpose q b))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (room : list_room (q*(q*b)) d u L (R*R*(R*R)) C.card
      (G*G) (mass R Q k*3*(mass R Q k*3)))
    (hl : 0 < L) (hp : 0 < D)
    (supply : ∀ a c, Y.Constructed p T B k (P.firstKey τ q) a →
      Y.Constructed p T B k (P.lastKey τ q) c →
      RowSupply C (P.waveLists τ q write read a c) D W A) :
    D * (log L - (q*A*b : ℕ)*log 2) ≤ W := by
  obtain ⟨a,u,first⟩ := table_exists sample (P.firstKey τ q)
  obtain ⟨c,v,last⟩ := table_exists sample (P.lastKey τ q)
  exact P.two_product_price radix digits nz root pq inv first last stable apart room
    hl hp (supply a c u v)

end Knowing.Routing
