import Knowing.CoverHashes

/-! # Many rows cannot agree on a large set of labels -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {r t u : ℕ}

abbrev Cell (r t u : ℕ) := Fin (r*t+1) × Masks u
abbrev Seed (r t u : ℕ) := Cell r t u → Bool

def column (c : Maps r t u) (x : Seed r t u) (y : Masks r) : Bool :=
  Batch.parity univ fun j => x (j,coordinate (c j) y)

theorem cell_bound (c : Maps r t u) (U : Finset (Seed r t u)) (S : Finset (Masks r))
    (j : Fin (r*t+1)) (uniq : Set.InjOn (coordinate (c j)) ↑S)
    (g : Seed r t u → Bool) (ok : ∀ y ∈ S, ∀ x ∈ U, g x = column c x y) :
    U.card ≤ 2 * 2^(Fintype.card (Cell r t u) - S.card) := by
  let a (y) : Cell r t u := (j,coordinate (c j) y)
  let taken := S.image a
  let other := (univ : Finset (Cell r t u)) \ taken
  have count : other.card = Fintype.card (Cell r t u) - S.card := by
    have eq : taken.card = S.card := card_image_of_injOn
      (fun _ ha _ hb e => uniq ha hb (congrArg Prod.snd e))
    rw [show other = univ \ taken from rfl,card_sdiff_of_subset (subset_univ _),eq,card_univ]
  let f (x : ↥U) : Bool × (↥other → Bool) := (g x.val,fun b => x.val b.val)
  have inj : Function.Injective f := by
    intro x y e
    have left : g x.val = g y.val := congrArg Prod.fst e
    have known (b) (hb : b ∉ taken) : x.val b = y.val b :=
      congrFun (congrArg Prod.snd e) (⟨b,mem_sdiff.mpr ⟨mem_univ _,hb⟩⟩ : ↥other)
    apply Subtype.ext
    funext b
    by_cases hit : b ∈ taken
    swap
    · exact known b hit
    obtain ⟨z,hz,rfl⟩ := mem_image.mp hit
    let h (w : Seed r t u) i := w (i,coordinate (c i) z)
    have sums : ∑ i, h x.val i = ∑ i, h y.val i :=
      (ok _ hz _ x.property).symm.trans (left.trans (ok _ hz _ y.property))
    have rest : ∑ i ∈ univ.erase j, h x.val i = ∑ i ∈ univ.erase j, h y.val i := by
      refine sum_congr rfl fun i hi => known _ ?_
      rintro mem
      obtain ⟨l,_,e⟩ := mem_image.mp mem
      exact (mem_erase.mp hi).1 (congrArg Prod.fst e.symm)
    rw [← add_sum_erase _ (h x.val) (mem_univ j),
        ← add_sum_erase _ (h y.val) (mem_univ j),rest] at sums
    exact add_right_cancel sums
  have b := Fintype.card_le_of_injective f inj
  rwa [Fintype.card_coe,Fintype.card_prod,Fintype.card_fun,Fintype.card_bool,
    Fintype.card_coe,count] at b

theorem label_test {J I Z : Type} [Fintype J] [Fintype I] [Fintype Z]
    (r : ℕ) (pos : 0 < t) (space : 2*(t*t) ≤ 2^u)
    (d : ℕ) (budget : 3*volume J I d ≤ 2^t)
    (size : width J Z d * t < 2^r) :
    ∃ c : Maps r t u, ∀ {Y H : Type} (P : Protocol (Seed r t u) Y I Z H) (h : H),
      ∃ l, ∃ T : Tree J Z (Seed r t u) d, Valid P (fun x => column c x l) h T := by
  obtain ⟨c,code⟩ := maps r pos space
  let n := Fintype.card (Cell r t u)
  let a := 2 * 2^(n-t) + 1
  have good : distinct (column c) a t := by
    intro U big g
    by_contra! lots
    obtain ⟨S,sub,count⟩ := exists_subset_card_eq lots.le
    obtain ⟨j,ij⟩ := code S count
    have b := cell_bound c U S j ij g (by
      intro y m
      have yes := sub m
      simp only [mem_filter] at yes
      exact yes.2)
    rw [count] at b
    exact (Nat.not_succ_le_self _ (big.trans b))
  have room : t ≤ n := by
    have le : t ≤ 2^u := (Nat.le_mul_self t).trans ((Nat.le_mul_of_pos_left _ (by decide)).trans space)
    unfold n Cell
    rw [Fintype.card_prod,Hash.labels]
    exact le.trans (Nat.le_mul_of_pos_left _ (by simp))
  have fits : volume J I d * a ≤ Fintype.card (Seed r t u) := by
    rw [show Fintype.card (Seed r t u) = 2^n from by simp [Seed,n]]
    have b : a ≤ 3 * 2^(n-t) := by
      have := Nat.one_le_pow (n-t) 2 (by decide)
      unfold a
      omega
    apply (Nat.mul_le_mul_left _ b).trans
    rw [← mul_assoc,mul_comm _ 3]
    exact (Nat.mul_le_mul_right _ budget).trans_eq
      (by rw [← pow_add,Nat.add_sub_of_le room])
  exact ⟨c,fun P h => certificate P h good fits (by rwa [Hash.labels])⟩

end Knowing.RoundProof
