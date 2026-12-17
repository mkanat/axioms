import Knowing.DepthTwoBound

/-! # Depth-two encoders with arbitrary gates and unrestricted output length -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity
variable {n b r : ℕ} {J : Type} [Fintype J]
  {v : Board n} {w : J → Finset Word} {M : Bits n → Word → Bool} {Y : Bits n → J → Bool}

/-- Every gate only observes its incoming wires. M and Y contain all middle
and final values for each binary message. The input wires are listed by source. -/
structure Computes (v : Board n) (w : J → Finset Word)
    (M : Bits n → Word → Bool) (Y : Bits n → J → Bool) : Prop where
  middle : ∀ S T a, (∀ i, a ∈ v i → (i ∈ S ↔ i ∈ T)) → M S a = M T a
  final : ∀ S T j, (∀ a ∈ w j, M S a = M T a) → Y S j = Y T j

def differences (Y : Bits n → J → Bool) (S T : Bits n) :=
  univ.filter fun j => Y S j ≠ Y T j

/-- Relative distance at least 1/(4ρ). -/
def Distance (Y : Bits n → J → Bool) (ρ : ℝ) :=
  ∀ S T, S ≠ T → (Fintype.card J:ℝ) ≤ 4*ρ*(differences Y S T).card

def outWires (w : J → Finset Word) := ∑ j, ((w j).card:ℝ)

def readers (w : J → Finset Word) (a : Word) := univ.filter fun j => a ∈ w j

def price (w : J → Finset Word) (ρ : ℝ) (a : Word) := ρ*(readers w a).card / Fintype.card J

omit [Fintype J] in
theorem Computes.support (c : Computes v w M Y) : Supported v M := by
  intro S T a h
  by_contra no
  apply h
  apply c.middle
  intro i m
  exact ⟨fun u => False.elim (no (mem_biUnion.mpr ⟨i,mem_union.mpr (.inl u),m⟩)),
    fun u => False.elim (no (mem_biUnion.mpr ⟨i,mem_union.mpr (.inr u),m⟩))⟩

theorem Computes.cover (c : Computes v w M Y) (S T : Bits n) :
    differences Y S T ⊆ (changed v M S T).biUnion (readers w) := by
  intro j h
  by_contra no
  apply (mem_filter.mp h).2
  apply c.final
  intro a ha
  by_contra ne
  obtain ⟨i,_,hi⟩ := mem_biUnion.mp (c.support S T a ne)
  exact no (mem_biUnion.mpr ⟨a,mem_filter.mpr
    ⟨mem_biUnion.mpr ⟨i,mem_univ i,hi⟩,ne⟩,mem_filter.mpr ⟨mem_univ j,ha⟩⟩)

theorem read_count (U : Finset Word) (w : J → Finset Word) :
    (∑ a ∈ U, ((readers w a).card:ℝ)) ≤ outWires w := by
  have eq (a) : ((readers w a).card:ℝ) = ∑ j, if a ∈ w j then (1:ℝ) else 0 := by
    simp [readers]
  simp_rw [eq]
  rw [sum_comm]
  apply sum_le_sum
  intro j _
  rw [← sum_filter,sum_const,nsmul_eq_mul,mul_one]
  exact Nat.cast_le.mpr (card_le_card fun a h => (mem_filter.mp h).2)

variable {ρ q K : ℝ} [Nonempty J]

theorem cost (w : J → Finset Word) (U : Finset Word) (hρ : 0 < ρ)
    (out : outWires w ≤ K*Fintype.card J) :
    wt (price w ρ) U ≤ ρ*K := by
  unfold wt price
  rw [← sum_div,← mul_sum,div_le_iff₀ (by positivity),mul_assoc]
  exact mul_le_mul_of_nonneg_left ((read_count U w).trans out) hρ.le

theorem Computes.distant (c : Computes v w M Y) (hρ : 0 < ρ) (dist : Distance Y ρ) :
    Distant v M (price w ρ) := by
  refine ⟨c.support,by intro a; unfold price; positivity,fun S T ne => ?_⟩
  have le := (Nat.cast_le (α:=ℝ)).mpr ((card_le_card (c.cover S T)).trans card_biUnion_le)
  rw [Nat.cast_sum] at le
  unfold wt price
  rw [← sum_div,← mul_sum,le_div_iff₀ (by positivity)]
  linarith [dist S T ne,mul_le_mul_of_nonneg_left le hρ.le]

/-- Main lower bound. The number of output coordinates is arbitrary and nonzero.
Both costs refer to average degrees. The distance factor scales the output cost. -/
theorem boolean_lower (c : Computes v w M Y) (hρ : 0 < ρ) (dist : Distance Y ρ)
    (hb : 0 < b) (hr : 0 < r) (size : 2^(8*(b*r)) ≤ n)
    (pq : 0 < q) (pk : 0 < K)
    (ins : wires v ≤ q*n) (outs : outWires w ≤ K*Fintype.card J)
    (prod : 2^20*q*(ρ*K) ≤ (2:ℝ)^b*r^2*(b*r)) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 64*(ρ*K) :=
  layers_lower (c.distant hρ dist) hb hr size pq (mul_pos hρ pk) ins (cost w _ hρ outs) prod

end Knowing.Encoder
