import Knowing.VariableReads

/-! # Average reads and errors of conflicting certificates -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

variable {n b r : ℕ} {J : Type} {M : Bits n → Word → Bool} {v : Board n}
  {w : Bits n → J → Finset Word} {Y Z : Bits n → J → Bool} {ρ q K : ℝ}

/-- A certificate names the bits observed on this message. Opposite answers
must conflict even when the two certificates use different sets of bits. -/
structure Certificates (v : Board n) (M : Bits n → Word → Bool)
    (w : Bits n → J → Finset Word) (Z : Bits n → J → Bool) : Prop where
  localBit : ∀ x y a, (∀ i, a ∈ v i → (i ∈ x ↔ i ∈ y)) → M x a = M y a
  conflict : ∀ x y j, Z x j ≠ Z y j →
    ∃ a ∈ w x j ∩ w y j, M x a ≠ M y a

variable [Fintype J]

def errors (Y Z : Bits n → J → Bool) (x : Bits n) :=
  univ.filter fun j => Y x j ≠ Z x j

def loss (Y Z : Bits n → J → Bool) (x : Bits n) :=
  ((errors Y Z x).card:ℝ) / Fintype.card J

def reads (w : Bits n → J → Finset Word) (x : Bits n) :=
  outWires (w x) / Fintype.card J

def covered (Y Z : Bits n → J → Bool) (w : Bits n → J → Finset Word)
    (x : Bits n) (A : Finset Word) :=
  errors Y Z x ∪ A.biUnion (readers (w x))

theorem Certificates.covered (c : Certificates v M w Z) (Y : Bits n → J → Bool)
    (x y : Bits n) (A B : Finset Word) (hit : ∀ a, M x a ≠ M y a → a ∈ A ∪ B) :
    differences Y x y ⊆ Encoder.covered Y Z w x A ∪ Encoder.covered Y Z w y B := by
  intro j hj
  have ne := (mem_filter.mp hj).2
  by_cases hx : Y x j = Z x j
  · by_cases hy : Y y j = Z y j
    · rw [hx,hy] at ne
      obtain ⟨a,ha,dif⟩ := c.conflict x y j ne
      obtain ⟨u,t⟩ := mem_inter.mp ha
      rcases mem_union.mp (hit a dif) with h|h
      · exact mem_union.mpr (.inl (mem_union.mpr (.inr (mem_biUnion.mpr
          ⟨a,h,mem_filter.mpr ⟨mem_univ _,u⟩⟩))))
      exact mem_union.mpr (.inr (mem_union.mpr (.inr (mem_biUnion.mpr
        ⟨a,h,mem_filter.mpr ⟨mem_univ _,t⟩⟩))))
    exact mem_union.mpr (.inr (mem_union.mpr (.inl (mem_filter.mpr ⟨mem_univ _,hy⟩))))
  exact mem_union.mpr (.inl (mem_union.mpr (.inl (mem_filter.mpr ⟨mem_univ _,hx⟩))))

theorem covered_count (Y Z : Bits n → J → Bool) (w : Bits n → J → Finset Word)
    (x : Bits n) (A : Finset Word) :
    ((covered Y Z w x A).card:ℝ) ≤ (errors Y Z x).card +
      ∑ a ∈ A, ((readers (w x) a).card:ℝ) := by
  exact_mod_cast (card_union_le ..).trans (Nat.add_le_add_left card_biUnion_le _)

variable [Nonempty J]

theorem Certificates.priced (c : Certificates v M w Z) (hρ : 0 < ρ)
    (dist : Distance Y ρ) :
    Conflicts v M (fun x => price (w x) ρ) (fun x => ρ*loss Y Z x) := by
  refine ⟨c.localBit,by intro x a; unfold price; positivity,
    by intro x; unfold loss; positivity,?_⟩
  intro x y ne A B hit
  have total := (Nat.cast_le (α:=ℝ)).mpr
    ((card_le_card (c.covered Y x y A B hit)).trans (card_union_le ..))
  rw [Nat.cast_add] at total
  have both := total.trans (add_le_add (covered_count Y Z w x A) (covered_count Y Z w y B))
  unfold wt price loss
  rw [← sum_div,← sum_div,← mul_sum,← mul_sum]
  field_simp
  linarith only [dist x y ne,mul_le_mul_of_nonneg_left both hρ.le]

theorem avg_scale {X : Type} [Fintype X] (f : X → ℝ) (a : ℝ) :
    avg (fun x => a*f x) = a*avg f := by
  rw [avg,avg,← mul_sum,mul_div_assoc]

/-- Average the loss and number of distinct bits read over a uniform input and a
uniform output coordinate. The index type may include a finite random seed. -/
theorem certificate_lower (c : Certificates v M w Z) (hρ : 0 < ρ)
    (dist : Distance Y ρ) (smallErr : ρ*avg (loss Y Z) ≤ 1/64)
    (hb : 0 < b) (hr : 0 < r) (size : 2^(8*(b*r)) ≤ n)
    (pq : 0 < q) (pk : 0 < K) (ins : wires v ≤ q*n) (outs : avg (reads w) ≤ K)
    (prod : 2^20*q*(ρ*K) ≤ (2:ℝ)^b*r^2*(b*r)) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 512*(ρ*K) := by
  apply variable_lower (c.priced hρ dist) (by rw [avg_scale]; exact smallErr)
    hb hr size pq (mul_pos hρ pk) ins _ prod
  refine le_trans (avg_mono (g:=fun x => ρ*reads w x) (fun x => ?_)) ?_
  · apply cost _ _ hρ
    rw [reads,div_mul_cancel₀ _ (by positivity)]
  rw [avg_scale]
  exact mul_le_mul_of_nonneg_left outs hρ.le

end Knowing.Encoder
