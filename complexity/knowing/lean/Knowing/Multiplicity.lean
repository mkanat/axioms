import Knowing.WideCore

/-! # Counting successful inputs even when different inputs give the same certificate -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {q D d R K : ℕ} {P : I → Finset X}

/-- A prescribed set of j ≤ D cells occurs with probability at most q^(-j). -/
def Flat (P : I → Finset X) (q D : ℕ) :=
  ∀ C : Finset X, C.card ≤ D →
    q^C.card * (univ.filter fun i => C ⊆ P i).card ≤ Fintype.card I

def mass (A : Finset I) (w : I → Finset X) (T : Finset X) :=
  (A.filter fun i => w i = T).card

def layer (A : Finset I) (w : I → Finset X) (j : ℕ) :=
  (A.image w).filter fun W => Nat.log 2 (mass A w W) = j

variable (A : Finset I) (w : I → Finset X)

omit [Fintype X] [Fintype I] in
theorem layer_weights {T : Finset X} {j : ℕ} (h : T ∈ layer A w j) :
    2^j ≤ mass A w T ∧ mass A w T ≤ 2*2^j := by
  obtain ⟨hw,eq⟩ := mem_filter.mp h
  obtain ⟨i,hi,rfl⟩ := mem_image.mp hw
  have pos : 0 < mass A w (w i) := card_pos.mpr ⟨i,mem_filter.mpr ⟨hi,rfl⟩⟩
  rw [← eq]
  refine ⟨Nat.pow_log_le_self 2 pos.ne',?_⟩
  rw [← pow_succ']
  exact (Nat.lt_pow_succ_log_self (by decide) _).le

omit [Fintype X] in
theorem counted (bound : ∀ i ∈ A, w i ⊆ P i) (C : Finset X) (j : ℕ) :
    2^j * (above (layer A w j) C).card ≤ (univ.filter fun i => C ⊆ P i).card := by
  let H := above (layer A w j) C
  have le : H.card * 2^j ≤ ∑ T ∈ H, mass A w T := by
    simpa using sum_le_sum (s:=H)
      (f:=fun _ => 2^j) (g:=mass A w) (fun _ h => (layer_weights A w (mem_filter.mp h).1).1)
  rw [mul_comm]
  apply le.trans
  simp only [mass,sum_card_fiberwise_eq_card_filter]
  apply card_le_card
  intro i hi
  obtain ⟨ha,he⟩ := mem_filter.mp hi
  exact mem_filter.mpr ⟨mem_univ _,(mem_filter.mp he).2.trans (bound i ha)⟩

theorem peak_count (flat : Flat P q D) (bound : ∀ i ∈ A, w i ⊆ P i)
    (width : ∀ i ∈ A, (w i).card ≤ D) (scale : K*R ≤ q) (pos : 0 < K)
    (j : ℕ) (big : ∀ C, peak R (layer A w j) C → (layer A w j).Nonempty → d ≤ C.card) :
    K^d * ((layer A w j).card * 2^j) ≤ Fintype.card I := by
  by_cases emp : layer A w j = ∅
  · simp [emp]
  have ne := ne_empty_iff_nonempty.mp emp
  obtain ⟨C,max⟩ := get_peak R (layer A w j)
  have le := big C max ne
  have small : C.card ≤ D := by
    obtain ⟨T,ht⟩ := max.opening ne
    obtain ⟨hm,sub⟩ := mem_filter.mp ht
    obtain ⟨i,hi,rfl⟩ := mem_image.mp (mem_filter.mp hm).1
    exact (card_le_card sub).trans (width i hi)
  calc
    _ ≤ K^C.card * (R^C.card * (above (layer A w j) C).card * 2^j) :=
      Nat.mul_le_mul (Nat.pow_le_pow_right pos le) (Nat.mul_le_mul_right _ max.bound)
    _ = (K*R)^C.card * (2^j * (above (layer A w j) C).card) := by rw [mul_pow]; ring
    _ ≤ q^C.card * (univ.filter fun i => C ⊆ P i).card :=
      Nat.mul_le_mul (Nat.pow_le_pow_left scale _) (counted A w bound C j)
    _ ≤ _ := flat C small


def bins (I : Type) [Fintype I] := Nat.log 2 (Fintype.card I) + 1

omit [Fintype X] [Fintype I] in
theorem layer_bound (j : ℕ) :
    (A.filter fun i => w i ∈ layer A w j).card ≤ 2*((layer A w j).card * 2^j) := by
  rw [← sum_card_fiberwise_eq_card_filter]
  have le : ∑ T ∈ layer A w j, mass A w T ≤ ∑ _T ∈ layer A w j, 2*2^j :=
    sum_le_sum fun T h => (layer_weights A w h).2
  exact le.trans_eq (by rw [sum_const,smul_eq_mul]; ring)

theorem rare (flat : Flat P q D) (bound : ∀ i ∈ A, w i ⊆ P i)
    (width : ∀ i ∈ A, (w i).card ≤ D) (scale : K*R ≤ q) (pos : 0 < K)
    (big : ∀ H ⊆ A.image w, H.Nonempty → ∀ C, peak R H C → d ≤ C.card) :
    K^d * A.card ≤ 2 * bins I * Fintype.card I := by
  let block j := A.filter fun i => w i ∈ layer A w j
  have all : A ⊆ (range (bins I)).biUnion block := by
    intro i h
    have le : mass A w (w i) ≤ Fintype.card I := card_le_univ _
    have mem : Nat.log 2 (mass A w (w i)) ∈ range (bins I) :=
      mem_range_succ_iff.mpr (Nat.log_mono_right le)
    exact mem_biUnion.mpr ⟨_,mem,mem_filter.mpr
      ⟨h,mem_filter.mpr ⟨mem_image_of_mem _ h,rfl⟩⟩⟩
  have step (j) : K^d * (block j).card ≤ 2 * Fintype.card I := by
    have h := peak_count A w flat bound width scale pos j
      (fun C max ne => big (layer A w j) (filter_subset ..) ne C max)
    apply (Nat.mul_le_mul_left _ (layer_bound A w j)).trans
    rw [mul_left_comm]
    exact Nat.mul_le_mul_left 2 h
  apply (Nat.mul_le_mul_left _ ((card_le_card all).trans card_biUnion_le)).trans
  rw [mul_sum]
  exact (sum_le_sum fun i _ => step i).trans_eq (by rw [sum_const,card_range,smul_eq_mul]; ring)

end Knowing.Packing.Smaller
