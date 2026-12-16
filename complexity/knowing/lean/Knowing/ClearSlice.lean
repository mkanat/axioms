import Knowing.GapTest

/-! # Deleting exceptional answers using local input restrictions -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I : Type} [Fintype I]
  {G : Finset (I → Bool)} {L : ℕ}

/-- Restrict the permitted bits at each input independently. -/
abbrev Pins (I : Type) := I → Bool → Prop
def fitsPins (p : Pins I) (x : I → Bool) := ∀ i, p i (x i)

private theorem split_inputs (big : Fintype.card I * L + 1 < G.card) :
    ∃ i, L ≤ (G.filter (fun x => x i = true)).card ∧
      L ≤ (G.filter (fun x => ¬x i = true)).card := by
  by_contra! h
  let a (i : I) := decide (L ≤ (G.filter (fun x => x i = true)).card)
  have small (i : I) : (G.filter fun x => x i ≠ a i).card ≤ L := by
    by_cases t : L ≤ (G.filter fun x => x i = true).card
    · simpa [a,t] using (h i t).le
    · simpa [a,t] using (not_le.mp t).le
  have cover : G ⊆ insert a (univ.biUnion fun i => G.filter fun x => x i ≠ a i) := by
    intro x hx
    by_cases e : x = a
    · exact mem_insert.mpr (.inl e)
    obtain ⟨i,hi⟩ := Function.ne_iff.mp e
    exact mem_insert.mpr (.inr (mem_biUnion.mpr ⟨i,mem_univ _,mem_filter.mpr ⟨hx,hi⟩⟩))
  refine big.not_ge ((card_le_card cover).trans ((card_insert_le _ _).trans
    (Nat.add_le_add_right (card_biUnion_le.trans ?_) _)))
  simpa using sum_le_sum (s:=univ) (fun i _ => small i)

omit [Fintype I] in
private theorem count_arms {α : Type} (S : Finset α) (f : α → Prop) [DecidablePred f] :
    (S.filter f).card + (S.filter fun x => ¬f x).card = S.card :=
  card_filter_add_card_filter_not _

private theorem ratio_arm {a b c d M : ℕ} (h : M*(c+d) ≤ a+b) :
    M*c ≤ a ∨ M*d ≤ b := by
  rw [Nat.mul_add] at h
  omega

/-- F may include inputs that also have a correct output. Multiplicity
of bad outputs is immaterial. Successive restrictions keep the ratio
until one side has no bad input at all. -/
theorem clear_slice (G F : Finset (I → Bool)) (keep : L ≤ G.card)
    (ratio : (Fintype.card I * L + 2) * F.card ≤ G.card) :
    ∃ p : Pins I, L ≤ (G.filter (fitsPins p)).card ∧ ∀ x ∈ F, ¬fitsPins p x := by
  by_cases empty : F = ∅
  · refine ⟨fun _ _ => True,?_,?_⟩
    · unfold fitsPins
      simp only [implies_true,filter_true]
      exact keep
    · simp [empty]
  have large := le_trans (Nat.le_mul_of_pos_right (Fintype.card I * L + 2)
    (card_pos.mpr (ne_empty_iff_nonempty.mp empty))) ratio
  obtain ⟨i,hi,hj⟩ := split_inputs (L:=L) (G:=G) (by omega)
  let t (x : I → Bool) := x i = true
  have ag := count_arms G t
  have af := count_arms F t
  have two := ratio_arm (a:=(G.filter t).card) (b:=(G.filter fun x => ¬t x).card)
    (c:=(F.filter t).card) (d:=(F.filter fun x => ¬t x).card)
    (M:=Fintype.card I * L + 2) (by rwa [ag,af])
  by_cases zero : L = 0
  · refine ⟨fun _ _ => False,by simp [zero],fun x _ hx => hx i⟩
  change L ≤ (G.filter t).card at hi
  change L ≤ (G.filter fun x => ¬t x).card at hj
  have dec₁ : (G.filter t).card < G.card := by omega
  have dec₂ : (G.filter fun x => ¬t x).card < G.card := by omega
  rcases two with yes|no
  · obtain ⟨p,hp,clean⟩ := clear_slice (G.filter t) (F.filter t) hi yes
    refine ⟨fun j b => p j b ∧ (j = i → b = true),hp.trans (card_le_card ?_),?_⟩
    · intro x hx
      obtain ⟨hxt,hxp⟩ := mem_filter.mp hx
      exact mem_filter.mpr ⟨(mem_filter.mp hxt).1,fun j =>
        ⟨hxp j,fun eq => by subst j; exact (mem_filter.mp hxt).2⟩⟩
    · intro x hx pin
      exact clean x (mem_filter.mpr ⟨hx,(pin i).2 rfl⟩) fun j => (pin j).1
  · obtain ⟨p,hp,clean⟩ := clear_slice (G.filter fun x => ¬t x)
      (F.filter fun x => ¬t x) hj no
    refine ⟨fun j b => p j b ∧ (j = i → b ≠ true),hp.trans (card_le_card ?_),?_⟩
    · intro x hx
      obtain ⟨hxt,hxp⟩ := mem_filter.mp hx
      exact mem_filter.mpr ⟨(mem_filter.mp hxt).1,fun j =>
        ⟨hxp j,fun eq => by subst j; exact (mem_filter.mp hxt).2⟩⟩
    · intro x hx pin
      exact clean x (mem_filter.mpr ⟨hx,(pin i).2 rfl⟩) fun j => (pin j).1
termination_by G.card
decreasing_by
  · exact dec₁
  · exact dec₂

end Knowing.Routing
