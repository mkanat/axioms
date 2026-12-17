import Knowing.ReplyWords

/-! # Counting the query supports and the parallel truth table -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I : Type} [Fintype I] {M : I → Finset A} {q k : ℕ}

abbrev Description (M : I → Finset A) (q k : ℕ) :=
  (Fin q → ↥(tests M)) × (↥(words q k) → Bool)

def predict (p : Description M q k) (i : I) :=
  let s := univ.filter fun j => i ∈ (p.1 j).val
  if h : s ∈ words q k then p.2 ⟨s,h⟩ else false

def name (M : I → Finset A) : Option A → ↥(tests M)
  | none => ⟨∅,mem_insert_self ..⟩
  | some a => ⟨_,test_mem M a⟩

theorem name_at (x : Option A) (i : I) : i ∈ (name M x).val ↔ yes x (M i) := by
  cases x <;> simp [name,support,yes]

theorem printed_encoding (size : ∀ i, (M i).card ≤ k) (all : Parallel M q) :
    Function.Surjective (predict (M:=M) (q:=q) (k:=k)) := by
  intro f
  obtain ⟨u,clean,g,e⟩ := all f
  let p : Description M q k := (fun j => name M (u j),fun y => g y.val)
  refine ⟨p,?_⟩
  funext i
  have eq : (univ.filter fun j => i ∈ (p.1 j).val) = view univ u (M i) := by
    ext j
    simp [p,view,name_at]
  have mem : view univ u (M i) ∈ words q k :=
    mem_filter.mpr ⟨mem_univ _,(view_size clean _ _).trans (size i)⟩
  unfold predict
  dsimp only
  rw [eq,dite_eq_left mem]
  exact e i

theorem short_names (size : ∀ i, (M i).card ≤ k) (all : Parallel M q) (pos : 0 < k) :
    (tests M).card ≤ 2^(bits k+2*q+13) := by
  have h := upper_general size all.universal
  have le := price_upper q k
  have cap : Fintype.card I ≤ 2^(q+5)*bits k := by
    have p : 0 < 2^q*bits k := Nat.mul_pos (by positivity) (Nat.clog_pos (by decide) (by omega))
    rw [pow_add,mul_right_comm]
    omega
  apply (distinct_tests size pos (by positivity) cap).trans
  rw [show 8=2^3 by decide,← pow_mul,← pow_add,← pow_add]
  apply Nat.pow_le_pow_right (by decide)
  omega

theorem parallel_upper {n : ℕ} (p : Printed q k n) :
    n ≤ layer q k + q*bits k + q*(2*q+13) := by
  obtain ⟨A,I,_,M,rfl,size,all⟩ := p
  by_cases pos : 0 < k
  · have le := Fintype.card_le_of_surjective _ (printed_encoding size all)
    rw [Fintype.card_prod,Fintype.card_fun,Fintype.card_fun,Fintype.card_fun,Fintype.card_coe,
      Fintype.card_coe,Fintype.card_fin,Fintype.card_bool,word_count] at le
    have u := le.trans (Nat.mul_le_mul_right _ (Nat.pow_le_pow_left (short_names size all pos) q))
    rw [← pow_mul,← pow_add] at u
    exact ((Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp u).trans_eq (by ring)
  have z : ∀ i, M i = ∅ := fun i => card_eq_zero.mp (by have := size i; omega)
  have bound : (labels M q).card ≤ 2 := two_outputs (.inr z)
  have full : labels M q = univ := eq_univ_of_forall fun f => labels_iff.mpr (all.universal f)
  rw [full,card_univ,Fintype.card_fun,Fintype.card_bool] at bound
  have small := (Nat.lt_pow_self (by decide : 1<2) (n:=Fintype.card I)).trans_le bound
  have := positive_layer q k
  omega

end Knowing.Capacity
