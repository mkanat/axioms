import Knowing.CliqueParts

/-! # Recovering a family of edge intersections from its uniform shadow -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

variable {I : Type} {A B : Finset (Finset I)} {k : ℕ} {S T : Finset I}

def shadow (k : ℕ) (A : Finset (Finset I)) (L : Finset I) :=
  L.card = k ∧ ∃ U ∈ A, L ⊆ U

structure Spaced (k : ℕ) (A : Finset (Finset I)) : Prop where
  positive : 0 < k
  large : ∀ S ∈ A, k ≤ S.card
  apart : ∀ S ∈ A, ∀ T ∈ A, S ≠ T → (S ∩ T).card + 1 < k

theorem Spaced.identify (ok : Spaced k A) (a : S ∈ A) (b : T ∈ A)
    {L : Finset I} (l : L ⊆ S) (r : L ⊆ T) (big : k ≤ L.card+1) : S = T := by
  by_contra ne
  have := card_le_card (subset_inter l r)
  have := ok.apart S a T b ne
  omega

/-- Keep k-1 positions fixed and vary the last one. -/
theorem enlarge (ok : Spaced k B) (sub : ∀ L, shadow k A L → shadow k B L)
    (a : S ∈ A) (big : k ≤ S.card) :
    ∃ T ∈ B, S ⊆ T := by
  obtain ⟨L,ls,num⟩ := exists_subset_card_eq big
  obtain ⟨T,t,lt'⟩ := (sub L ⟨num,S,a,ls⟩).2
  refine ⟨T,t,?_⟩
  intro x hx
  by_cases inside : x ∈ L
  · exact lt' inside
  obtain ⟨i,hi⟩ := card_pos.mp (num.symm ▸ ok.positive)
  let R := L.erase i
  have sz : R.card+1 = k := (card_erase_add_one hi).trans num
  have lo : R ⊆ L := erase_subset _ _
  have yes : shadow k A (insert x R) :=
    ⟨(card_insert_of_notMem (fun h => inside (lo h))).trans sz,S,a,
      insert_subset hx (lo.trans ls)⟩
  obtain ⟨U,u,hu⟩ := (sub _ yes).2
  have eq := ok.identify t u (lo.trans lt') ((subset_insert _ _).trans hu) sz.symm.le
  exact eq.symm ▸ hu (mem_insert_self _ _)

theorem restore (a : Spaced k A) (b : Spaced k B)
    (eq : ∀ L, shadow k A L ↔ shadow k B L) :
    A = B := by
  have include' {U V : Finset (Finset I)} (u : Spaced k U) (v : Spaced k V)
      (same : ∀ L, shadow k U L ↔ shadow k V L) : U ⊆ V := by
    intro S h
    have big := u.large S h
    obtain ⟨T,t,st⟩ := enlarge v (fun L => (same L).mp) h big
    obtain ⟨W,w,tw⟩ := enlarge u (fun L => (same L).mpr) t (v.large T t)
    have e := u.identify h w (Subset.refl S) (st.trans tw) (by omega)
    exact (Subset.antisymm st (e.symm ▸ tw)) ▸ t
  exact Subset.antisymm (include' a b eq) (include' b a fun L => (eq L).symm)

end Knowing.GuardProfile
