import Knowing.Deformation
import Knowing.Routing

/-! # A single shared message and arbitrary local computation -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {V G F : Type} [Fintype V] [DecidableEq V] [DecidableEq G] [Field F]

/-- At t the value for i is recoverable from a single common message and
the assignment in its destination group. All functions are unrestricted. -/
def Local (P : Path V F) (t : F) (s d : V → G) (r : ℕ) :=
  ∃ (msg : Finset V → Fin (2^r)) (read : V → Fin (2^r) → Finset V → F),
    ∀ x i, (P x i).eval t = read i (msg x) (x ∩ fiber s (d i))

private theorem seen_le {P : Path V F} {t : F} {s d : V → G} {r : ℕ} (loc : Local P t s d r)
    (H : Finset G) :
    (univ.image (Seen P t (inGroups d H))).card ≤ 2^(r + (inGroups s H).card) := by
  obtain ⟨msg,read,out⟩ := loc
  let code (u : Fin (2^r) × Finset V) (i : V) :=
    if i ∈ inGroups d H then read i u.1 (u.2 ∩ fiber s (d i)) else 0
  let M := (univ : Finset (Fin (2^r))) ×ˢ (inGroups s H).powerset
  have sub : (univ.image (Seen P t (inGroups d H))) ⊆ M.image code := by
    refine image_subset_iff.mpr ?_
    intro x _
    refine mem_image.mpr ⟨(msg x, x ∩ inGroups s H),
      mem_product.mpr ⟨mem_univ _,mem_powerset.mpr inter_subset_right⟩,?_⟩
    funext i
    by_cases hi : i ∈ inGroups d H
    · have a : fiber s (d i) ⊆ inGroups s H := by
        intro j hj
        refine mem_filter.mpr ⟨mem_univ _,?_⟩
        rw [(mem_filter.mp hj).2]
        exact (mem_filter.mp hi).2
      simp [code,Seen,hi,out,inter_assoc,inter_eq_right.mpr a]
    · simp [code,Seen,hi]
  exact (card_le_card sub).trans (card_image_le.trans (by simp [M,pow_add]))

private def switch (P : Path V F) (x y : Finset V) (i : V) : F[X] :=
  if i ∈ x then P y i else if i ∈ y then 1 else 0

private theorem replaceBits {P : Path V F} {t : F} {s d : V → G} {r : ℕ} (loc : Local P t s d r)
    (x : Finset V) : Local (switch P x) t s (target s d x) r := by
  obtain ⟨msg,read,out⟩ := loc
  refine ⟨msg, fun i m z => if i ∈ x then read i m z else if i ∈ z then 1 else 0, ?_⟩
  intro y i
  by_cases hi : i ∈ x
  · simp [switch,hi,target,out]
  · by_cases e : i ∈ y <;> simp [switch,hi,target,e,fiber]

variable [Fintype G]

/-- Total output displacement across all evaluation points. Each sample
may change the input partition, destinations, decoding and message length. -/
theorem displacement (P : Path V F) (initial : Starts P) {R L : ℕ}
    (deg : ∀ x i, (P x i).natDegree ≤ R) (width : Fintype.card V + 1 ≤ 2^L)
    (T : Finset F) (s d : F → V → G) (r : F → ℕ) (A : ℕ) (pos : 0 < A)
    (cap : ∀ t ∈ T, ∀ g, 2*(fiber (s t) g).card ≤ A^2)
    (loc : ∀ t ∈ T, Local P t (s t) (d t) (r t)) :
    ∑ t ∈ T, (moving (s t) (d t)).card ≤
      8*A*((∑ t ∈ T, r t) + 2*L*(Fintype.card V*R)) := by
  let D x t := target (s t) (d t) x
  let B := (∑ t ∈ T, r t) + 2*L*(Fintype.card V*R)
  have one (x : Finset V) : ∑ t ∈ T, extra (s t) (D x t) ≤ (B:ℤ) := by
    have start : Starts (switch P x) := by
      intro y i
      by_cases a : i ∈ x <;> by_cases b : i ∈ y <;> simp [switch,a,b,initial y i]
    have cost (y i) : (switch P x y i).natDegree ≤ R := by
      by_cases a : i ∈ x <;> by_cases b : i ∈ y <;> simp [switch,a,b,deg y i]
    let H t := over (s t) (D x t)
    have e := deficit _ start cost width T (fun t => inGroups (D x t) (H t))
      (fun t => r t + (inGroups (s t) (H t)).card)
      (fun t h => seen_le (replaceBits (loc t h) x) (H t))
    rw [sum_add_distrib, add_right_comm] at e
    simp only [extra, sum_sub_distrib, ← Nat.cast_sum]
    rw [sub_le_iff_le_add]
    exact_mod_cast e
  have hp : 0 < (A:ℤ) := by exact_mod_cast pos
  have m := sum_le_sum fun t ht =>
    switches (s t) (d t) A hp (fun g => by exact_mod_cast cap t ht g)
  rw [← mul_sum,← Nat.cast_sum,← mul_sum,sum_comm] at m
  have a := sum_le_sum (s:=univ) fun x _ => one x
  rw [sum_const,card_univ,Fintype.card_finset,nsmul_eq_mul,Nat.cast_pow,Nat.cast_ofNat] at a
  have v : 0 < volume V := by unfold volume; positivity
  have endBound : ((∑ t ∈ T, (moving (s t) (d t)).card : ℕ):ℤ) ≤ 8*A*(B:ℤ) := by
    apply le_of_mul_le_mul_left _ v
    refine m.trans ((mul_le_mul_of_nonneg_left a (by positivity : 0 ≤ 8*(A:ℤ))).trans ?_)
    unfold volume
    exact le_of_eq (by ring)
  exact_mod_cast endBound

end Knowing.Deform
