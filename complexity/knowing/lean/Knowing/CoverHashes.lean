import Knowing.RoundSupply

/-! # A small list of linear maps injective on each short list of labels -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {I G : Type} [Fintype I] [Code I] [AddCommGroup G] [Fintype G] [Code G]
  {r t u : ℕ}

def splits (c : I → G) (S : Finset (Finset I)) :=
  Set.InjOn (Hash.value c) ↑S

omit [Code G] [Fintype G] [Code I] [Fintype I] in
theorem collision_pos (c : I → G) (S : Finset (Finset I)) (bad : ¬splits c S) :
    0 < Hash.clash (Hash.value c) S := by
  by_contra! ne
  apply bad
  intro x hx y hy e
  by_contra diff
  have h : 0 < Hash.clash (Hash.value c) S :=
    card_pos.mpr ⟨(x,y),mem_filter.mpr ⟨mem_offDiag.mpr ⟨hx,hy,diff⟩,e⟩⟩
  omega

theorem halve (q : Finset (Finset (Finset I))) (pos : 0 < t)
    (sz : ∀ s ∈ q, s.card = t) (space : 2*(t*t) ≤ Fintype.card G) :
    ∃ c : I → G, 2*(q.filter fun s => ¬splits c s).card ≤ q.card := by
  let c := Hash.code (G:=G) id q
  let b := q.filter fun s => ¬splits c s
  let e := fun s => Hash.clash (Hash.value c) s
  have le : b.card ≤ ∑ s ∈ q, e s := by
    have each : ∑ _ ∈ b, 1 ≤ ∑ s ∈ b, e s :=
      sum_le_sum fun s hs => collision_pos c _ (mem_filter.mp hs).2
    rw [sum_const,Nat.nsmul_eq_mul,mul_one] at each
    exact each.trans (sum_le_sum_of_subset (filter_subset ..))
  refine ⟨c,Nat.le_of_mul_le_mul_right ?_ (by positivity : 0 < t*t)⟩
  rw [mul_assoc,mul_comm _ (t*t),← mul_assoc]
  exact (Nat.mul_le_mul space le).trans ((Hash.energy (G:=G) id q sz).trans
    (Nat.mul_le_mul_left _ (Nat.sub_le ..)))

theorem split_all (q : Finset (Finset (Finset I))) (pos : 0 < t)
    (sz : ∀ s ∈ q, s.card = t) (space : 2*(t*t) ≤ Fintype.card G) (enough : q.card < 2^u) :
    ∃ c : Fin u → I → G, ∀ s ∈ q, ∃ j, splits (c j) s := by
  induction u generalizing q with
  | zero =>
    have emp : q = ∅ := card_eq_zero.mp (by rw [pow_zero] at enough; omega)
    exact ⟨fun _ _ => 0,by simp [emp]⟩
  | succ u ih =>
    obtain ⟨a,half⟩ := halve q pos sz space
    let b := q.filter fun s => ¬splits a s
    have lt : b.card < 2^u := by
      rw [pow_succ] at enough
      unfold b
      omega
    obtain ⟨c,rest⟩ := ih b (fun _ h => sz _ (mem_filter.mp h).1) lt
    refine ⟨Fin.cons a c,fun s hs => ?_⟩
    by_cases ok : splits a s
    · exact ⟨0,by simpa using ok⟩
    obtain ⟨i,h⟩ := rest s (mem_filter.mpr ⟨hs,ok⟩)
    exact ⟨i.succ,by simpa using h⟩

def support (y : Masks r) := univ.filter fun i => y i = true

theorem support_injective (r : ℕ) : Function.Injective (support (r:=r)) := by
  intro x y e
  funext i
  have m := Finset.ext_iff.mp e i
  apply Bool.eq_iff_iff.mpr
  simpa only [support,mem_filter,mem_univ,true_and] using m

abbrev Maps (r t u : ℕ) := Fin (r*t+1) → Fin r → Masks u

def coordinate (c : Fin r → Masks u) (y : Masks r) := Hash.value c (support y)

theorem maps (r : ℕ) (pos : 0 < t) (space : 2*(t*t) ≤ 2^u) :
    ∃ c : Maps r t u, ∀ S : Finset (Masks r), S.card = t →
      ∃ j, Set.InjOn (coordinate (c j)) ↑S := by
  let q := (univ : Finset (Finset (Fin r))).powersetCard t
  have sz (s) (hs : s ∈ q) := (mem_powersetCard.mp hs).2
  have big : 2*(t*t) ≤ Fintype.card (Masks u) := by rwa [Hash.labels]
  have enough : q.card < 2^(r*t+1) := by
    unfold q
    rw [card_powersetCard,card_univ,Fintype.card_finset,Fintype.card_fin]
    exact (Nat.choose_le_pow _ _).trans_lt (by
      rw [← pow_mul]
      exact pow_lt_pow_right₀ (by decide : 1 < (2:ℕ)) (by omega))
  obtain ⟨c,sep⟩ := split_all q pos sz big enough
  refine ⟨c,fun S count => ?_⟩
  have eq := card_image_of_injective S (support_injective _)
  obtain ⟨j,ok⟩ := sep (S.image support) (mem_powersetCard.mpr ⟨subset_univ _,eq.trans count⟩)
  exact ⟨j,fun x hx y hy same => support_injective _
    (ok (mem_image_of_mem _ hx) (mem_image_of_mem _ hy) same)⟩

end Knowing.RoundProof
