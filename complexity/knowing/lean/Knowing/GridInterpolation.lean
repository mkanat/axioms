import Knowing.GridSpecialization
import Mathlib.Data.Finset.Prod
import Mathlib.Data.Fintype.Card

/-! # Interpolating on a list of two-seed locations -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {L I V W : Type} [Field L] [Fintype I] {J b : ℕ} {S : Finset L} {u : L}

omit [Field L] in
theorem Enough.mono {n : ℕ} {P Q : L → L → Prop} (h : Enough S n P)
    (imply : ∀ s ∈ S, ∀ t ∈ S, P s t → Q s t) : Enough S n Q := by
  apply h.trans
  apply card_le_card
  intro t ht
  obtain ⟨mem,many⟩ := mem_filter.mp ht
  refine mem_filter.mpr ⟨mem,many.trans (card_le_card ?_)⟩
  intro s hs
  obtain ⟨hs,e⟩ := mem_filter.mp hs
  exact mem_filter.mpr ⟨hs,imply _ hs _ mem e⟩

omit [Field L] in
theorem Enough.every {n : ℕ} {P : L → L → Prop} (room : n ≤ S.card)
    (all : ∀ s ∈ S, ∀ t ∈ S, P s t) : Enough S n P := by
  apply room.trans
  apply card_le_card
  intro t ht
  refine mem_filter.mpr ⟨ht,room.trans (card_le_card ?_)⟩
  exact fun s hs => mem_filter.mpr ⟨hs,all _ hs _ ht⟩

theorem score_sub (u : L) (c d : Array2 J I L) (s t : L) (v : I → L) :
    score u (c-d) s t v = score u c s t v - score u d s t v := by
  simp only [score,Pi.sub_apply,sub_mul,sum_sub_distrib,mul_sub]

/-- The first dimension is a coefficient for each of the two seeds.
The final index selects a test of the stored vector. -/
theorem interpolate [Fintype L] (u : L) (test : V → I → L)
    (T : Finset (L × L × V)) (small : T.card < J * (J * Fintype.card I)) :
    ∃ c : Array2 J I L, c ≠ 0 ∧
      ∀ s t v, (s,t,v) ∈ T → score u c s t (test v) = 0 := by
  let samples (c : Array2 J I L) (a : ↥T) :=
    score u c a.val.1 a.val.2.1 (test a.val.2.2)
  have count : Fintype.card (↥T → L) < Fintype.card (Array2 J I L) := by
    simp only [Array2,Fintype.card_fun,Fintype.card_coe,Fintype.card_fin,← pow_mul]
    apply Nat.pow_lt_pow_right (Fintype.one_lt_card)
    exact small.trans_eq (by ring)
  obtain ⟨c,d,ne,eq⟩ := Fintype.exists_ne_map_eq_of_card_lt samples count
  refine ⟨c-d,sub_ne_zero.mpr ne,?_⟩
  intro s t v hv
  rw [score_sub]
  exact sub_eq_zero.mpr (congrFun eq ⟨(s,t,v),hv⟩)

theorem relation [Fintype L] (outside : u ∉ S) (tag : W → L → L → V)
    (test : V → I → L)
    (left : ∀ x i t, Low b (fun s => test (tag x s t) i))
    (right : ∀ x i s, Low b (fun t => test (tag x s t) i))
    (T : Finset (L × L × V)) (small : T.card < J * (J * Fintype.card I)) :
    ∃ w : I → L, (∃ i, w i ≠ 0) ∧
      ∀ x, Enough S (J+b) (fun s t => (s,t,tag x s t) ∈ T) →
        ∑ i, w i * test (tag x u u) i = 0 := by
  obtain ⟨c,nz,zero⟩ := interpolate u test T small
  obtain ⟨a,z,first⟩ := leading nz
  refine ⟨c a z,first.2.2,?_⟩
  intro x hits
  exact on_grid (v := fun s t => test (tag x s t)) first outside (left x) (right x)
    (hits.mono fun _ _ _ _ h => zero _ _ _ h)

end Knowing.CoreGap
