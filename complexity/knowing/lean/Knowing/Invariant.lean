import Knowing.Survival

/-!
# An invariant set supplied by a mixed matching

Mix one piece of σ with the other two pieces of τ. Any perfect
matching in the result uses σ on a set U and τ outside it. Thus
σ and τ have the same image on U. A suitable piece puts many
of the unrepeated rows of σ into U.
-/

namespace Knowing.Split
open Finset Matching
variable {V : Type} [Fintype V] [DecidableEq V]

def stable (σ τ : Equiv.Perm V) (U : Finset V) :=
  ∀ i, σ.symm (τ i) ∈ U ↔ i ∈ U

omit [Fintype V] [DecidableEq V] in
theorem same_image (σ τ π : Equiv.Perm V) (U : Finset V)
    (h₁ : ∀ i ∈ U, σ i = π i) (h₂ : ∀ i ∉ U, τ i = π i) : stable σ τ U := by
  intro i
  constructor
  · intro hi
    by_contra h
    have eq := h₁ _ hi
    rw [Equiv.apply_symm_apply] at eq
    exact h ((π.injective (eq.symm.trans (h₂ _ h))) ▸ hi)
  · intro hi
    let j := π.symm (τ i)
    have e : π j = τ i := π.apply_symm_apply _
    have hj : j ∈ U := by
      by_contra h
      exact h (τ.injective ((h₂ j h).trans e) |>.symm ▸ hi)
    rw [← e,← h₁ j hj,Equiv.symm_apply_apply]
    exact hj

def exclusive (s : Tests V) (t : Fin 3) :=
  univ.filter (fun i => s.owner i = t ∧ i ∉ s.repeated)

theorem exclusive_small {d w : ℕ} {f : Triple V} {σ : Equiv.Perm V} {s : Tests V}
    (h : Explains f d w σ s) (t : Fin 3) :
    (exclusive s t).card ≤ (Fintype.card V+1)/2 := by
  have le := h.balanced t
  rw [count,Fintype.card_subtype] at le
  refine le_trans (card_le_card ?_) le
  exact fun i hi => mem_filter.mpr ⟨mem_univ _,(mem_filter.mp hi).2.1⟩

theorem exclusive_disjoint (s : Tests V) (t : Fin 3) :
    Disjoint (exclusive s t) s.repeated := by
  exact disjoint_left.mpr (fun i hi => (mem_filter.mp hi).2.2)

def minimum (n d : ℕ) := (n - 2*d + 2)/3

private theorem many (s u : Tests V) {d : ℕ}
    (hs : s.repeated.card ≤ d) (hu : u.repeated.card ≤ d) :
    ∃ t, minimum (Fintype.card V) d ≤
      #{i | i ∉ s.repeated ∪ u.repeated ∧ u.owner i = t} := by
  let A := (s.repeated ∪ u.repeated)ᶜ
  have h := card_union_le s.repeated u.repeated
  have total : ∑ t, (A.filter (fun i => u.owner i = t)).card =
      Fintype.card V - (s.repeated ∪ u.repeated).card := by
    rw [sum_card_fiberwise_eq_card_filter]
    simp only [mem_univ,filter_true_of_mem (fun _ _ => trivial)]
    exact card_compl _
  obtain ⟨t,_,ht⟩ := exists_max_image univ
    (fun t => (A.filter (fun i => u.owner i = t)).card) univ_nonempty
  have peak := sum_le_card_nsmul univ _ _ ht
  rw [total,card_univ,Fintype.card_fin,smul_eq_mul] at peak
  refine ⟨t,?_⟩
  have eq : univ.filter (fun i => i ∉ s.repeated ∪ u.repeated ∧ u.owner i = t) =
      A.filter (fun i => u.owner i = t) := by ext; simp [A]
  rw [eq,minimum]
  omega

theorem invariant {f : Triple V} (hf : Sound f) {d w : ℕ}
    {σ τ : Equiv.Perm V} {s u : Tests V} {G : V × V → Bool}
    (hs : Explains f d w σ s) (hu : Explains f d w τ u)
    (ss : survives s σ G) (su : survives u τ G) :
    ∃ t B L, B ⊆ exclusive s t ∧ L ⊆ s.repeated ∧
      minimum (Fintype.card V) d ≤ B.card ∧ stable σ τ (B ∪ L) := by
  classical
  obtain ⟨t,large⟩ := many s u hs.copies hu.copies
  let g : Graph V := fun x y =>
    (σ x = y ∧ s.asks t x) ∨ (τ x = y ∧ ∃ b, b ≠ t ∧ u.asks b x)
  have inside (x y) (h : g x y) : G (x,y) = true := by
    rcases h with ⟨rfl,_⟩ | ⟨rfl,_⟩
    · exact ss.1 x
    · exact su.1 x
  have good (b) : f b g := by
    by_cases hb : b = t
    · subst b
      apply hs.works t g (fun x hx => Or.inl ⟨rfl,hx⟩)
      intro e he hg
      exact Bool.false_ne_true ((ss.2 e he).symm.trans (inside _ _ hg))
    · apply hu.works b g (fun x hx => Or.inr ⟨rfl,b,hb,hx⟩)
      intro e he hg
      exact Bool.false_ne_true ((su.2 e he).symm.trans (inside _ _ hg))
  obtain ⟨π,hπ⟩ := hf g good
  let U := univ.filter (fun i => σ i = π i ∧ s.asks t i)
  have yes (i) (hi : i ∈ U) := (mem_filter.mp hi).2
  have no (i) (hi : i ∉ U) : τ i = π i :=
    ((hπ i).resolve_left (fun m => hi (mem_filter.mpr ⟨mem_univ _,m⟩))).1
  refine ⟨t,U \ s.repeated, U ∩ s.repeated,?_,inter_subset_right,?_,?_⟩
  · intro i hi
    obtain ⟨h,k⟩ := mem_sdiff.mp hi
    exact mem_filter.mpr ⟨mem_univ _,(yes i h).2.resolve_right k,k⟩
  · refine le_trans large (card_le_card ?_)
    intro i hi
    obtain ⟨h,e⟩ := (mem_filter.mp hi).2
    rw [mem_union,not_or] at h
    refine mem_sdiff.mpr ⟨mem_filter.mpr ⟨mem_univ _,?_⟩,h.1⟩
    apply (hπ i).resolve_right
    rintro ⟨_,b,hb,ask⟩
    exact hb ((ask.resolve_right h.2).symm.trans e)
  · have split : U \ s.repeated ∪ U ∩ s.repeated = U := by
      ext i
      simp only [mem_union,mem_sdiff,mem_inter]
      tauto
    rw [split]
    exact same_image _ _ π _ (fun i hi => (yes i hi).1) no

end Knowing.Split
