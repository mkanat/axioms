import Knowing.Tradeoff

/-!
# Sharpness without repetition or absent-edge tests

Partition the rows in half. Name a candidate image for the smaller
part. Two pieces certify the two restricted matchings, and the third
piece imposes no further condition.
-/

namespace Knowing.Split
open Matching Finset
variable {V : Type} [Fintype V] [DecidableEq V]

def halvesTriple (S T : Finset V) : Triple V := fun t g =>
  ∃ σ : Equiv.Perm V, (∀ i, i ∈ S ↔ σ i ∈ T) ∧
    ∀ i, (if i ∈ S then (0:Fin 3) else 1) = t → g i (σ i)

theorem halves_sound (S T : Finset V) : Sound (halvesTriple S T) := by
  intro g h
  obtain ⟨a,ha,pa⟩ := h 0
  obtain ⟨b,hb,pb⟩ := h 1
  let f (i : V) := if i ∈ S then a i else b i
  have preserves (i : V) : i ∈ S ↔ f i ∈ T := by
    unfold f
    split
    · exact ha i
    · exact hb i
  have inj : Function.Injective f := by
    intro i j eq
    have e := (preserves i).trans ((show f i ∈ T ↔ f j ∈ T by rw [eq]).trans (preserves j).symm)
    unfold f at eq
    simp only [e] at eq
    split at eq
    · exact a.injective eq
    · exact b.injective eq
  refine ⟨Equiv.ofBijective f (⟨inj,Finite.surjective_of_injective inj⟩),?_⟩
  intro i
  change g i (if i ∈ S then a i else b i)
  split
  · exact pa i (by simp_all)
  · exact pb i (by simp_all)

def two (S : Finset V) (i : V) := if i ∈ S then (0:Fin 3) else 1

theorem two_sizes (S : Finset V) :
    count (two S) 0 = S.card ∧ count (two S) 1 = Fintype.card V - S.card ∧
    count (two S) 2 = 0 := by
  refine ⟨by simp [count,two,Fintype.card_subtype],?_,?_⟩
  · rw [count,Fintype.card_subtype]
    have h : univ.filter (fun i => two S i = 1) = Sᶜ := by
      ext i
      by_cases hi : i ∈ S <;> simp [two,hi]
    rw [h,card_compl]
  · rw [count,Fintype.card_subtype]
    apply card_eq_zero.mpr
    apply eq_empty_iff_forall_notMem.mpr
    intro i hi
    have h : two S i = 2 := (mem_filter.mp hi).2
    unfold two at h
    split at h <;> contradiction

theorem halves_balanced (S : Finset V) (hS : S.card = Fintype.card V / 2) : Balanced (two S) := by
  obtain ⟨a,b,c⟩ := two_sizes S
  intro t
  fin_cases t
  · exact le_trans a.le (by omega)
  · exact le_trans b.le (by omega)
  · exact le_trans c.le (by omega)

abbrev Images (V : Type) [Fintype V] [DecidableEq V] :=
  ↥(powersetCard (Fintype.card V / 2) (univ : Finset V))

theorem sharp (V : Type) [Fintype V] [DecidableEq V] :
    Fintype.card (Images V) = (Fintype.card V).choose (Fintype.card V / 2) ∧
    ∃ F : Images V → Triple V, (∀ i, Sound (F i)) ∧
      ∀ σ : Equiv.Perm V, ∃ i s, Explains (F i) 0 0 σ s := by
  refine ⟨by simp [Images],?_⟩
  obtain ⟨S,_,hS⟩ := exists_subset_card_eq
    (s := (univ : Finset V)) (n := Fintype.card V / 2) (by rw [card_univ]; omega)
  let F (i : Images V) := halvesTriple S i.val
  refine ⟨F,fun i => halves_sound S i.val,?_⟩
  intro σ
  let i : Images V := ⟨S.image σ,mem_powersetCard.mpr
    ⟨subset_univ _, (card_image_of_injective _ σ.injective).trans hS⟩⟩
  refine ⟨i,⟨two S,∅,∅⟩,halves_balanced S hS,by simp,by simp,by simp,?_⟩
  intro t g hp _
  refine ⟨σ,fun x => Iff.intro (fun hx => mem_image_of_mem σ hx) ?_,?_⟩
  · intro hx
    obtain ⟨y,hy,he⟩ := mem_image.mp hx
    exact σ.injective he ▸ hy
  · exact fun x hx => hp x (Or.inl hx)

end Knowing.Split
