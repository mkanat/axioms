import Knowing.ProbeClass

/-! # Subfamilies with disjoint ranges wherever an address varies -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {X Y J I : Type} {a : ℕ}

def changes (f : X → Y) (R : Finset X) (v : Y) :=
  (∃ x ∈ R, f x = v) ∧ (∃ x ∈ R, f x ≠ v)

theorem changes.mono {f : X → Y} {A B : Finset X} {v : Y}
    (sub : A ⊆ B) (h : changes f A v) : changes f B v := by
  obtain ⟨⟨x,hx,e⟩,y,hy,d⟩ := h
  exact ⟨⟨x,sub hx,e⟩,y,sub hy,d⟩

def separated (f : X → Y) (J₀ : Finset J) (R : J → Finset X) :=
  ∀ i ∈ J₀, ∀ j ∈ J₀, ∀ v, changes f (R i) v → changes f (R j) v → i=j

theorem separated.shrink {f : X → Y} {J₀ : Finset J} {R T : J → Finset X}
    (h : separated f J₀ R) (sub : ∀ j ∈ J₀, T j ⊆ R j) : separated f J₀ T :=
  fun i hi j hj v a b => h i hi j hj v (a.mono (sub i hi)) (b.mono (sub j hj))

def restrictRange (f : X → Y) (R : Finset X) (U : Finset Y) :=
  R.filter fun x => f x ∈ U

variable {f : X → Y} {R : J → Finset X} {J₀ : Finset J} {U : Finset Y}

/-- Pick the smallest number of addresses that supply enough rows in any pool. -/
theorem select (f : X → Y) (ne : J₀.Nonempty) (big : ∀ j ∈ J₀, a ≤ (R j).card) :
    ∃ U : Finset Y, (∃ i ∈ J₀, a ≤ (restrictRange f (R i) U).card) ∧
      ∀ W ⊆ U, W.card < U.card → ∀ j ∈ J₀, (restrictRange f (R j) W).card < a := by
  let D := J₀.biUnion fun j => (R j).image f
  let T := D.powerset.filter fun W => ∃ i ∈ J₀, a ≤ (restrictRange f (R i) W).card
  have mem : D ∈ T := by
    obtain ⟨i,hi⟩ := ne
    refine mem_filter.mpr ⟨mem_powerset.mpr (Subset.refl _),i,hi,(big i hi).trans ?_⟩
    exact card_le_card fun x hx => mem_filter.mpr
      ⟨hx,mem_biUnion.mpr ⟨i,hi,mem_image_of_mem f hx⟩⟩
  obtain ⟨U,hu,best⟩ := T.exists_min_image Finset.card ⟨_,mem⟩
  obtain ⟨small,ok⟩ := mem_filter.mp hu
  refine ⟨U,ok,fun W sub lt j hj => lt_of_not_ge fun contrary => ?_⟩
  exact lt.not_ge (best W (mem_filter.mpr
    ⟨mem_powerset.mpr (sub.trans (mem_powerset.mp small)),j,hj,contrary⟩))

theorem selected_loss (large : 1 < U.card) (minimal :
    ∀ W ⊆ U, W.card < U.card → ∀ j ∈ J₀, (restrictRange f (R j) W).card < a)
    (j : J) (hj : j ∈ J₀) : (restrictRange f (R j) U).card ≤ 2*a := by
  obtain ⟨v,hv⟩ := card_pos.mp (by omega : 0 < U.card)
  have sub : restrictRange f (R j) U ⊆
      restrictRange f (R j) {v} ∪ restrictRange f (R j) (U.erase v) := by
    intro x hx
    obtain ⟨mem,m⟩ := mem_filter.mp hx
    by_cases e : f x = v
    · exact mem_union_left _ (mem_filter.mpr ⟨mem,mem_singleton.mpr e⟩)
    exact mem_union_right _ (mem_filter.mpr ⟨mem,mem_erase.mpr ⟨e,m⟩⟩)
  rw [two_mul]
  exact (card_le_card sub).trans ((card_union_le ..).trans (Nat.add_le_add
    (minimal {v} (singleton_subset_iff.mpr hv) (by simpa using large) j hj).le
    (minimal _ (erase_subset _ _) (card_erase_lt_of_mem hv) j hj).le))


theorem separate (f : X → Y) (a : ℕ) (J₀ : Finset J) (R : J → Finset X)
    (big : ∀ j ∈ J₀, 2 * J₀.card * a ≤ (R j).card) :
    ∃ T : J → Finset X, (∀ j ∈ J₀, T j ⊆ R j ∧ a ≤ (T j).card) ∧ separated f J₀ T := by
  induction J₀ using Finset.strongInductionOn generalizing R with
  | _ J₀ ih =>
    by_cases ne : J₀.Nonempty
    swap
    · rw [not_nonempty_iff_eq_empty.mp ne]
      exact ⟨R,by simp,by simp [separated]⟩
    have pos := card_pos.mpr ne
    have enough (j) (hj : j ∈ J₀) : a ≤ (R j).card :=
      (Nat.le_mul_of_pos_left _ (by positivity)).trans (big j hj)
    obtain ⟨U,⟨i,hi,keep⟩,least⟩ := select f ne enough
    let D := J₀.erase i
    let V := if 1 < U.card then U else ∅
    let P := fun j => R j \ restrictRange f (R j) V
    have fits (j) (hj : j ∈ D) : 2 * D.card * a ≤ (P j).card := by
      have mem := (mem_erase.mp hj).2
      have loss : (restrictRange f (R j) V).card ≤ 2*a := by
        unfold V
        split
        · next large => exact selected_loss large least j mem
        simp [restrictRange]
      apply le_trans _ (le_card_sdiff ..)
      have eq : 2*D.card*a + 2*a = 2*J₀.card*a := by
        rw [← add_mul,show 2*D.card+2=2*J₀.card by
          unfold D
          rw [card_erase_of_mem hi]
          omega]
      have le := big j mem
      omega
    obtain ⟨T,all,sep⟩ := ih D (erase_ssubset hi) P fits
    let W := restrictRange f (R i) U
    have clash {v} (ch : changes f W v) (j) (h : j ∈ D) (other : changes f (T j) v) : False := by
      obtain ⟨⟨x,hx,rfl⟩,y,hy,ne⟩ := ch
      have a1 : f x ∈ U := (mem_filter.mp hx).2
      have a2 : f y ∈ U := (mem_filter.mp hy).2
      have large := one_lt_card.mpr ⟨f y,a2,f x,a1,ne⟩
      obtain ⟨z,hz,e⟩ := other.1
      have m := mem_sdiff.mp ((all j h).1 hz)
      exact m.2 (mem_filter.mpr ⟨m.1,by simpa [V,large,e] using a1⟩)
    refine ⟨Function.update T i W,?_,?_⟩
    · intro j hj
      by_cases same : j = i
      · subst j
        rw [Function.update_self]
        exact ⟨filter_subset ..,keep⟩
      rw [Function.update_of_ne same]
      obtain ⟨sub,fit⟩ := all j (mem_erase.mpr ⟨same,hj⟩)
      exact ⟨sub.trans sdiff_subset,fit⟩
    intro j hj l hl v m n
    by_cases ej : j = i
    · subst j
      rw [Function.update_self] at m
      by_contra ne
      rw [Function.update_of_ne (Ne.symm ne)] at n
      exact clash m l (mem_erase.mpr ⟨Ne.symm ne,hl⟩) n
    rw [Function.update_of_ne ej] at m
    have jm : j ∈ D := mem_erase.mpr ⟨ej,hj⟩
    by_cases el : l = i
    · subst l
      rw [Function.update_self] at n
      exact (clash n j jm m).elim
    rw [Function.update_of_ne el] at n
    exact sep j jm l (mem_erase.mpr ⟨el,hl⟩) v m n

end Knowing.RoundProof
