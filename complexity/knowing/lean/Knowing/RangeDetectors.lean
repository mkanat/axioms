import Knowing.XorEncoder

/-! # Assembling range detectors into one code -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash Batch Blocks SparseParity Fast

variable {n g d q K C : ℕ} {I : Type} [Fintype I]

def index (i : I) := put (Fintype.equivFin I i).val

def matrix (f : I → Masks n) : Board n :=
  fun x => (univ.filter fun i => f i x = true).image index

theorem read_index (f : I → Masks n) (i : I) : entry (matrix f) (index i) = f i := by
  funext x
  apply Bool.eq_iff_iff.mpr
  simp only [entry,matrix,decide_eq_true_eq,mem_image,mem_filter,mem_univ,true_and]
  constructor
  · rintro ⟨a,h,e⟩
    have eq : a = i := (Fintype.equivFin I).injective (Fin.ext (Code.inj e))
    exact eq ▸ h
  exact fun h => ⟨i,h,rfl⟩

/-- Each row uses q wires. For every support of size in [u,gu], at least a
1/K fraction of the columns compute a one. -/
structure Detects (f : I → Masks n) (g u q K : ℕ) : Prop where
  width : ∀ x, Advice.count (fun i => f i x = true) ≤ q
  hit : ∀ s : Bits n, u ≤ s.card → s.card ≤ g*u →
    Fintype.card I ≤ K*Advice.count (fun i => parity s (f i) = true)

theorem floor_scale {s : ℕ} (base : 2 ≤ g) (pos : 0 < s) (size : s ≤ g^d) :
    ∃ j : Fin (d+1), g^j.val ≤ s ∧ s ≤ g*g^j.val := by
  refine ⟨⟨Nat.log g s,Nat.lt_succ_of_le ?_⟩,Nat.pow_log_le_self _ pos.ne',?_⟩
  · exact (Nat.pow_le_pow_iff_right base).mp ((Nat.pow_log_le_self g pos.ne').trans size)
  · change s ≤ g*g^(Nat.log g s)
    rw [← pow_succ']
    exact (Nat.lt_pow_succ_log_self base s).le

abbrev Tickets (g : ℕ) (I : Fin (d+1) → Type) :=
  Σ j : Fin (d+1), I j × Fin (g^(d-j.val))

variable {A : Fin (d+1) → Type} [∀ j, Fintype (A j)]

theorem samples (size : ∀ j, Fintype.card (A j) = C*g^j.val) :
    Fintype.card (Tickets g A) = (d+1)*(C*g^d) := by
  have eq (j : Fin (d+1)) : Fintype.card (A j) * g^(d-j.val) = C*g^d := by
    rw [size,mul_assoc,← pow_add,Nat.add_sub_of_le (by omega)]
  simp only [Tickets,Fintype.card_sigma,Fintype.card_prod,Fintype.card_fin,eq,
    sum_const,card_univ,smul_eq_mul]

def name (u : Tickets g A) := index (⟨u.1,u.2.1⟩ : Σ j, A j)

def allColumns (f : ∀ j, A j → Masks n) : (Σ j, A j) → Masks n := fun u => f u.1 u.2

theorem sampled_hits (f : ∀ j, A j → Masks n) (s : Bits n) (j : Fin (d+1)) :
    Advice.count (fun i => parity s (f j i) = true) * g^(d-j.val) ≤
      Advice.count (fun t : Tickets g A =>
        parity s (entry (matrix (allColumns f)) (name t)) = true) := by
  let pack := fun z : A j × Fin (g^(d-j.val)) => (⟨j,z⟩ : Tickets g A)
  have inj : Function.Injective pack := by intro u v e; simpa [pack] using e
  let U := (univ.filter fun i => parity s (f j i) = true) ×ˢ (univ : Finset (Fin (g^(d-j.val))))
  have sub : U.image pack ⊆ univ.filter fun t : Tickets g A =>
      parity s (entry (matrix (allColumns f)) (name t)) = true := by
    intro t ht
    obtain ⟨⟨a,r⟩,ha,rfl⟩ := mem_image.mp ht
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    rw [name,read_index]
    exact (mem_filter.mp (mem_product.mp ha).1).2
  rw [Advice.count_card,Advice.count_card]
  simpa only [U,card_image_of_injective _ inj,card_product,card_univ,Fintype.card_fin]
    using card_le_card sub

theorem assemble (base : 2 ≤ g) (fit : n ≤ g^d)
    (count : 0 < C) (pay : 0 < K) (f : ∀ j, A j → Masks n)
    (size : ∀ j, Fintype.card (A j) = C*g^j.val)
    (detect : ∀ j, Detects (f j) g (g^j.val) q K) :
    Balanced n ((d+1)*q) ((d+1)*K*2) := by
  let v := matrix (allColumns f)
  have few (x) : (v x).card ≤ (d+1)*q := by
    refine card_image_le.trans ?_
    rw [← Advice.count_card,Advice.count,Fintype.sum_sigma]
    refine (sum_le_sum (fun j _ => (detect j).width x)).trans_eq ?_
    rw [sum_const,smul_eq_mul,card_univ,Fintype.card_fin]
  have pos : 0 < Fintype.card (Tickets g A) := by rw [samples size]; positivity
  let : Nonempty (Tickets g A) := Fintype.card_pos_iff.mp pos
  apply from_columns (a:=name (g:=g) (A:=A)) few (by positivity)
  intro s ne
  have len : s.card ≤ n := by simpa using card_le_univ s
  obtain ⟨j,lo,hi⟩ := floor_scale base (card_pos.mpr ne) (len.trans fit)
  have h := (detect j).hit s lo hi
  rw [samples size]
  have eq : C*g^d = Fintype.card (A j) * g^(d-j.val) := by
    rw [size,mul_assoc,← pow_add,Nat.add_sub_of_le (by omega)]
  rw [eq,mul_assoc (d+1) K]
  refine Nat.mul_le_mul_left _ ((Nat.mul_le_mul_right _ h).trans ?_)
  rw [mul_assoc]
  exact Nat.mul_le_mul_left _ (sampled_hits f s j)

end Knowing.Encoder
