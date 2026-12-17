import Knowing.ProbePrices

/-! # The number of patterns and an upper bound on shattering -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I : Type} [Fintype I] {M : I → Finset A} {q k : ℕ}

abbrev Packet (I : Type) [Fintype I] (q k : ℕ) :=
  Bool × ∀ j : Fin k, ↥(archive I (k-j.val) (q.choose (j.val+1)))

def packet (size : ∀ i, (M i).card ≤ k) (T : Tree A) (d : T.depth ≤ q) : Packet I q k :=
  (T.answer [],fun j => ⟨T.record size j.val,mem_filter.mpr
    ⟨mem_univ _,T.budget size d j.val⟩⟩)

def Solves (M : I → Finset A) (q : ℕ) (f : I → Bool) :=
  ∃ T : Tree A, T.depth ≤ q ∧ ∀ i, T.result (M i) = f i

def Shatters (M : I → Finset A) (q : ℕ) := ∀ f, Solves M q f

theorem count_patterns (size : ∀ i, (M i).card ≤ k) (F : Finset (I → Bool))
    (ok : ∀ f ∈ F, Solves M q f) : F.card ≤ Fintype.card (Packet I q k) := by
  choose T depth spec using fun f : ↥F => ok f.val f.property
  rw [← Fintype.card_coe]
  apply Fintype.card_le_of_injective (fun f => packet size (T f) (depth f))
  intro f g e
  apply Subtype.ext
  funext i
  rw [← spec f,← spec g]
  exact Tree.restore (size:=size) (congrArg Prod.fst e) (fun j hj =>
    congrArg Subtype.val (congrFun (congrArg Prod.snd e) ⟨j,hj⟩)) i

theorem packets (I : Type) [Fintype I] (q k : ℕ) :
    (Fintype.card (Packet I q k) : ℝ) ≤
      2 * 2^(14*effort q k) * ((7/6)^Fintype.card I)^2 := by
  let N := Fintype.card I
  let f (j : ℕ) := charge (k-j) (scale (k-j)) ^ q.choose (j+1)
  let g (j : ℕ) := rate (scale (k-j))
  rw [Fintype.card_prod,Fintype.card_bool,Fintype.card_pi,Nat.cast_mul,Nat.cast_prod,
    Nat.cast_ofNat]
  simp only [Fintype.card_coe]
  rw [Fin.prod_univ_eq_prod_range (fun j => ((archive I (k-j) (q.choose (j+1))).card : ℝ))]
  have bound (j) (hj : j ∈ range k) :
      ((archive I (k-j) (q.choose (j+1))).card : ℝ) ≤ f j * (g j ^ N)^2 :=
    record_count _ _ (Nat.sub_pos_of_lt (mem_range.mp hj)) (scale_ge _)
  apply (mul_le_mul_of_nonneg_left (prod_le_prod₀ (fun _ _ => by positivity) bound)
    (by norm_num : (0:ℝ) ≤ 2)).trans
  rw [prod_mul_distrib,prod_pow,prod_pow,← mul_assoc]
  have hg : 0 ≤ ∏ j ∈ range k, g j := prod_nonneg fun _ _ => by
    unfold g rate scale
    positivity
  exact mul_le_mul (mul_le_mul_of_nonneg_left (bill q k) (by norm_num))
    (pow_le_pow_left₀ (by positivity) (pow_le_pow_left₀ hg (overhead_cap k) N) _) (sq_nonneg _)
    (by positivity)

theorem squeeze {n t : ℕ} (bound : (2:ℝ)^n ≤ 2*2^t*((7/6)^n)^2) : n ≤ 2+2*t := by
  have sqbound := pow_le_pow_left₀ (by positivity) bound 2
  have small : (((7/6:ℝ)^n)^2)^2 ≤ 2^n := by
    rw [← pow_mul,← pow_mul,mul_comm n,pow_mul]
    exact pow_le_pow_left₀ (by positivity) (by norm_num) n
  rw [mul_pow,mul_pow,← pow_mul _ t,← pow_add,mul_comm t 2] at sqbound
  rw [sq] at sqbound
  have e := sqbound.trans (mul_le_mul_of_nonneg_left small (by positivity))
  exact (pow_le_pow_iff_right₀ (by norm_num : (1:ℝ)<2)).mp
    (le_of_mul_le_mul_right e (by positivity))

theorem upper (size : ∀ i, (M i).card ≤ k) (full : Shatters M q) :
    Fintype.card I ≤ 2 + 28*effort q k := by
  have h := count_patterns size univ (fun f _ => full f)
  rw [card_univ,Fintype.card_fun,Fintype.card_bool] at h
  have le : (2:ℝ)^Fintype.card I ≤ Fintype.card (Packet I q k) := by exact_mod_cast h
  have bound := squeeze (le.trans (packets I q k))
  omega

end Knowing.Capacity
