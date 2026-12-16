import Knowing.Escapes

/-!
# The exact repetition threshold when absence checks are forbidden

For every row and every column some piece must always require the
incident edge. Otherwise mixing one counterexample per piece leaves
the vertex isolated. Permute the column labels against the row labels
so that every agreement has the same colour.
-/

namespace Knowing.Split
open Matching Finset
variable {V : Type} [Fintype V] [DecidableEq V]

omit [DecidableEq V] in
private theorem responsible {f : Triple V} (hf : Sound f) {d : ℕ}
    (a : Equiv.Perm V → Tests V) (ha : ∀ σ, Explains f d 0 σ (a σ)) (vertex : V → V → Prop)
    (unique : ∀ π : Equiv.Perm V, ∀ i j, vertex i (π i) → vertex j (π j) → i = j)
    (hit : ∀ π : Equiv.Perm V, ∃ i, vertex i (π i)) :
    ∃ t, ∀ σ : Equiv.Perm V, ∀ i, vertex i (σ i) → (a σ).asks t i := by
  by_contra! h
  choose π k hv he using h
  let g : Graph V := fun i j => ∃ t, π t i = j ∧ (a (π t)).asks t i
  have ok (t) : f t g := by
    apply (ha (π t)).works t g (fun i hi => ⟨t,rfl,hi⟩)
    have hz := card_eq_zero.mp (Nat.eq_zero_of_le_zero (ha (π t)).misses)
    simp [hz]
  obtain ⟨ρ,hρ⟩ := hf g ok
  obtain ⟨i,hi⟩ := hit ρ
  obtain ⟨t,eq,ht⟩ := hρ i
  have hh : vertex i (π t i) := eq.symm ▸ hi
  exact he t (unique (π t) i (k t) hh (hv t) ▸ ht)

private theorem agreements (r c : V → Fin 3) :
    ∃ (σ : Equiv.Perm V) (b : Fin 3), ∀ i, r i = c (σ i) → r i = b := by
  let fixed (σ : Equiv.Perm V) := univ.filter (fun i => r i = c (σ i))
  obtain ⟨σ,_,least⟩ := exists_min_image univ (fun σ => (fixed σ).card) univ_nonempty
  by_cases h : (fixed σ).Nonempty
  case neg =>
    exact ⟨σ,0,fun i hi => (h ⟨i,mem_filter.mpr ⟨mem_univ _,hi⟩⟩).elim⟩
  obtain ⟨i,hi⟩ := h
  have ri := (mem_filter.mp hi).2
  refine ⟨σ,r i,?_⟩
  intro j rj
  by_contra hne
  have ni : i ∉ fixed (switch σ i j) := by
    intro h
    have e : r i = c (σ j) := by simpa [switch] using (mem_filter.mp h).2
    exact hne (rj.trans e.symm)
  have nj : j ∉ fixed (switch σ i j) := by
    intro h
    have e : r j = c (σ i) := by simpa [switch] using (mem_filter.mp h).2
    exact hne (e.trans ri.symm)
  have sub : fixed (switch σ i j) ⊆ fixed σ := by
    intro k hk
    have ki : k ≠ i := fun e => ni (e ▸ hk)
    have kj : k ≠ j := fun e => nj (e ▸ hk)
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    simpa [switch,Equiv.swap_apply_of_ne_of_ne ki kj] using (mem_filter.mp hk).2
  exact (not_lt.mpr (least _ (mem_univ _)))
    (card_lt_card ((ssubset_iff_of_subset sub).mpr ⟨i,hi,ni⟩))

theorem repeats {f : Triple V} (hf : Sound f) {d : ℕ}
    (all : ∀ σ : Equiv.Perm V, ∃ s, Explains f d 0 σ s) : Fintype.card V / 2 ≤ d := by
  choose a ha using all
  have row (i : V) : ∃ t, ∀ σ, (a σ).asks t i := by
    obtain ⟨t,ht⟩ := responsible hf a ha (fun x _ => x = i)
      (fun _ _ _ h k => h.trans k.symm) (fun _ => ⟨i,rfl⟩)
    exact ⟨t,fun σ => ht σ _ rfl⟩
  have col (j : V) : ∃ t, ∀ σ : Equiv.Perm V, ∀ i, σ i = j → (a σ).asks t i :=
    responsible hf a ha (fun _ y => y = j)
      (fun π _ _ h k => π.injective (h.trans k.symm)) (fun π => ⟨π.symm j,π.apply_symm_apply _⟩)
  choose r hr using row
  choose c hc using col
  obtain ⟨σ,b,hb⟩ := agreements r c
  have sub : univ ⊆ (a σ).repeated ∪ univ.filter (fun i => (a σ).owner i = b) := by
    intro i _
    by_cases hi : i ∈ (a σ).repeated
    · exact mem_union_left _ hi
    have x := (hr i σ).resolve_right hi
    have y := (hc (σ i) σ i rfl).resolve_right hi
    exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,x.trans (hb i (x.symm.trans y))⟩)
  have bound := le_trans (card_le_card sub) (card_union_le _ _)
  rw [card_univ, ← Fintype.card_subtype] at bound
  have cap := (ha σ).balanced b
  unfold count at cap
  have copies := (ha σ).copies
  omega

theorem repeat_exact (V : Type) [Fintype V] [DecidableEq V] (d : ℕ) :
    (∃ f : Triple V, Sound f ∧ ∀ σ : Equiv.Perm V, ∃ s, Explains f d 0 σ s) ↔
    Fintype.card V / 2 ≤ d := by
  constructor
  · rintro ⟨_,hf,all⟩
    exact repeats hf all
  · intro hd
    obtain ⟨f,hf,all⟩ := repeat_half V
    refine ⟨f,hf,?_⟩
    intro σ
    obtain ⟨s,h⟩ := all σ
    exact ⟨s,{h with copies := h.copies.trans hd}⟩

end Knowing.Split
