import Knowing.ProductSlope

/-! # A single step shared by all rows -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

def shiftedBase (A : Finset ℕ) (h : ℕ) := A.filter fun z => z+h ∈ A

variable {T M : ℕ} {A : Finset ℕ}

private theorem same_block (T : ℕ) (pos : 0 < T) (A : Finset ℕ) :
    Hash.clash (· / T) A ≤ 2 * ∑ h ∈ range T, (shiftedBase A h).card := by
  let S := (range T).sigma (shiftedBase A)
  let pair : ((_ : ℕ) × ℕ) → ℕ × ℕ := fun p => (p.2,p.2+p.1)
  have side {x y : ℕ} (hx : x ∈ A) (hy : y ∈ A) (eq : x/T = y/T) (lt : x < y) :
      (x,y) ∈ S.image pair := by
    have rem := Nat.mod_lt y pos
    have ex := Nat.mod_add_div x T
    have ey := Nat.mod_add_div y T
    rw [eq] at ex
    refine mem_image.mpr ⟨⟨y-x,x⟩,mem_sigma.mpr
      ⟨mem_range.mpr (by change y-x < T; omega),mem_filter.mpr ⟨hx,by rwa [Nat.add_sub_of_le lt.le]⟩⟩,?_⟩
    simp [pair,Nat.add_sub_of_le lt.le]
  have sub : A.offDiag.filter (fun p => p.1/T = p.2/T) ⊆
      S.image pair ∪ S.image (Prod.swap ∘ pair) := by
    rintro ⟨x,y⟩ hp
    obtain ⟨p,eq⟩ := mem_filter.mp hp
    obtain ⟨hx,hy,ne⟩ := mem_offDiag.mp p
    rcases lt_or_gt_of_ne ne with lt|lt
    · exact mem_union_left _ (side hx hy eq lt)
    · obtain ⟨v,hv,h⟩ := mem_image.mp (side hy hx eq.symm lt)
      exact mem_union_right _ (mem_image.mpr ⟨v,hv,by rw [Function.comp_apply,h]; rfl⟩)
  rw [← card_sigma,two_mul]
  convert (card_le_card sub).trans ((card_union_le ..).trans
    (Nat.add_le_add card_image_le card_image_le)) using 1
  unfold Hash.clash
  congr!

theorem block_energy (small : A ⊆ range (M*T)) (pos : 0 < T) :
    A.card^2 ≤ M * (M*T + 2 * ∑ h ∈ range T, (shiftedBase A h).card) := by
  have blocks : A.image (· / T) ⊆ range M := by
    intro n hn
    obtain ⟨x,hx,rfl⟩ := mem_image.mp hn
    exact mem_range.mpr ((Nat.div_lt_iff_lt_mul pos).mpr (mem_range.mp (small hx)))
  refine (Hash.cauchy (· / T) A).trans (Nat.mul_le_mul ?_ (Nat.add_le_add
    ((card_le_card small).trans_eq (card_range _)) (same_block T pos A)))
  convert (card_le_card blocks).trans_eq (card_range _) using 1
  congr!

variable {X : Type} [Fintype X] {rows : X → Finset ℕ}

def hitsIn (rows : X → Finset ℕ) := ∑ x, (rows x).card

def step_room (R M T F L hits : ℕ) :=
  R * (M * (R*(M*T) + 2 * (T*L + F*(R*(M*T))))) < hits^2

theorem common_step {F L : ℕ} (small : ∀ x, rows x ⊆ range (M*T)) (pos : 0 < T)
    (enough : step_room (Fintype.card X) M T F L (hitsIn rows)) :
    ∃ h < T, F ≤ h ∧ L < hitsIn (fun x => shiftedBase (rows x) h) := by
  by_contra! bad
  have cap : ∑ h ∈ range T, hitsIn (fun x => shiftedBase (rows x) h) ≤
      T*L + F*(Fintype.card X*(M*T)) := by
    have each (h) (ht : h ∈ range T) : hitsIn (fun x => shiftedBase (rows x) h) ≤
        L + (if h < F then Fintype.card X*(M*T) else 0) := by
      split
      · have size : ∀ x, (shiftedBase (rows x) h).card ≤ M*T := fun x =>
          (card_le_card ((filter_subset _ _).trans (small x))).trans_eq (card_range _)
        exact le_trans (sum_le_sum fun x _ => size x) (by simp)
      · rename_i ge
        simpa using bad h (mem_range.mp ht) (le_of_not_gt ge)
    have cnt := sum_le_sum each
    rw [sum_add_distrib,sum_const,card_range,smul_eq_mul,← sum_filter,sum_const,smul_eq_mul] at cnt
    have sub : ((range T).filter fun h => h < F) ⊆ range F :=
      fun _ t => mem_range.mpr (mem_filter.mp t).2
    exact cnt.trans (Nat.add_le_add_left
      (Nat.mul_le_mul_right _ ((card_le_card sub).trans_eq (card_range _))) _)
  have cs : hitsIn rows ^ 2 ≤ Fintype.card X * ∑ x, (rows x).card^2 := by
    simpa [hitsIn] using sum_mul_sq_le_sq_mul_sq univ (fun _ : X => (1:ℕ)) (fun x => (rows x).card)
  refine enough.not_ge (cs.trans (Nat.mul_le_mul_left _
    ((sum_le_sum (s:=univ) (fun x _ => block_energy (small x) pos)).trans ?_)))
  rw [← mul_sum,sum_add_distrib,sum_const,card_univ,smul_eq_mul,← mul_sum,sum_comm]
  exact Nat.mul_le_mul_left _ (Nat.add_le_add_left (Nat.mul_le_mul_left _ cap) _)

end Knowing.Routing
