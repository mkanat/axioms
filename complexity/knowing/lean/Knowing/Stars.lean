import Knowing.BlockFlow
import Mathlib.Data.Fintype.Perm
import Mathlib.Data.Fintype.Sum
import Mathlib.Data.Nat.Factorial.Basic

/-! # The two orbits used for amplification -/

noncomputable section
namespace Knowing.Inversions
open Matching Finset
open scoped Classical

variable {V : Type}

abbrev Moves (V : Type) := Equiv.Perm V × Equiv.Perm V

def permute (a : Moves V) (g : Graph V) : Graph V := fun i j => g (a.1 i) (a.2 j)

theorem permute_inputs (a : Moves V) : Projection (permute a) := by
  rintro f (⟨p,h⟩|⟨i,j,h⟩)
  · exact Or.inl ⟨p,fun _ => h _⟩
  exact Or.inr ⟨a.1 i,a.2 j,fun _ => h _⟩

def bright (a : Moves V) : Graph V := permute a (fun i j => i = j)
def dark (Q : Finset V) (a : Moves V) : Graph V := permute a (fun i j => i ∈ Q ∨ j ∈ Q)

theorem bright_yes (a : Moves V) : perfect (bright a) :=
  ⟨a.1.trans a.2.symm,fun i => by simp [bright,permute]⟩

theorem dark_thin (Q : Finset V) (a : Moves V) : Thin (2*Q.card) (dark Q a) := by
  refine ⟨Q.image a.1.symm,Q.image a.2.symm,?_,?_⟩
  · rw [two_mul]
    exact Nat.add_le_add card_image_le card_image_le
  intro i j h
  rcases h with hi|hj
  · exact Or.inl (mem_image.mpr ⟨_,hi,by simp⟩)
  exact Or.inr (mem_image.mpr ⟨_,hj,by simp⟩)

variable [Fintype V] [DecidableEq V]

def hit (g : Graph V) (σ : Equiv.Perm V) := univ.filter fun i => g i (σ i)

/-- A permutation can include arbitrary additional pairs outside the matching. -/
def hasSize (q : ℕ) (g : Graph V) := ∃ σ, q ≤ (hit g σ).card

omit [DecidableEq V] in
theorem hits_extend {g : Graph V} {m : Finset V} {f : V → V}
    (edges : ∀ i ∈ m, g i (f i)) (inj : Set.InjOn f m) :
    hasSize m.card g := by
  classical
  obtain ⟨a,h⟩ := Finset.exists_equiv_extend_of_card_eq
    (s:=m) (t:=univ) (card_univ).symm (subset_univ _) inj
  let e := a.trans ⟨Subtype.val,fun i => ⟨i,mem_univ i⟩,fun _ => rfl,fun _ => rfl⟩
  refine ⟨e,card_le_card fun i hi => mem_filter.mpr ⟨mem_univ i,?_⟩⟩
  rw [show e i = f i from h i hi]
  exact edges _ hi

private theorem move_inside {a b : Finset V} (le : a.card ≤ b.card) :
    ∃ σ : Equiv.Perm V, ∀ i ∈ a, σ i ∈ b := by
  obtain ⟨c,sub,eq⟩ := exists_subset_card_eq le
  let e := Finset.equivOfCardEq eq.symm
  let f := fun i => if h : i ∈ a then (e ⟨i,h⟩).val else i
  have ok (i) (hi : i ∈ a) : f i = (e ⟨i,hi⟩).val := by simp [f,hi]
  have inj : Set.InjOn f a := by
    intro i hi j hj same
    rw [ok i hi,ok j hj] at same
    exact congrArg Subtype.val (e.injective (Subtype.ext same))
  obtain ⟨σ,h⟩ := Finset.exists_equiv_extend_of_card_eq
    (s:=a) (t:=univ) (card_univ).symm (subset_univ _) inj
  let u := σ.trans ⟨Subtype.val,fun i => ⟨i,mem_univ i⟩,fun _ => rfl,fun _ => rfl⟩
  refine ⟨u,fun i hi => ?_⟩
  rw [show u i = f i from h i hi,ok i hi]
  exact sub (e ⟨i,hi⟩).property

theorem dark_covers (Q : Finset V) (g : Graph V) (h : ¬hasSize Q.card g) :
    ∃ a, ∀ i j, g i j → dark Q a i j := by
  obtain ⟨σ,_,best⟩ := univ.exists_max_image (fun σ => (hit g σ).card) univ_nonempty
  have lt : (hit g σ).card < Q.card := lt_of_not_ge (fun ge => h ⟨σ,ge⟩)
  let R := hit g σ
  obtain ⟨α,row⟩ := move_inside lt.le
  obtain ⟨β,col⟩ := move_inside (show (R.image σ).card ≤ Q.card from card_image_le.trans lt.le)
  refine ⟨(α,β),fun i j edge => ?_⟩
  by_cases r : i ∈ R
  · exact Or.inl (row i r)
  by_cases c : j ∈ R.image σ
  · exact Or.inr (col j c)
  let τ := σ.trans (Equiv.swap (σ i) j)
  have sub : insert i R ⊆ hit g τ := by
    intro k hk
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    rcases mem_insert.mp hk with rfl|a
    · simpa [τ] using edge
    have x : σ k ≠ σ i := σ.injective.ne (ne_of_mem_of_not_mem a r)
    have y : σ k ≠ j := fun e => c (mem_image.mpr ⟨k,a,e⟩)
    rw [show τ k = σ k from Equiv.swap_apply_of_ne_of_ne x y]
    exact (mem_filter.mp a).2
  have bigger := (card_le_card sub).trans (best τ (mem_univ τ))
  rw [card_insert_of_notMem r] at bigger
  exact (Nat.not_succ_le_self _ bigger).elim

end Knowing.Inversions
