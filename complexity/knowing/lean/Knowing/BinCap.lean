import Knowing.CliqueParts

/-! # Two copies of a bin guard permit at most two data vertices at the threshold -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability

abbrev Cell (A : Type) := A × A
abbrev Guard (A : Type) := (A × Bool) × Bool × Bool

variable {A : Type} {U : Finset (Guard A)} {T : Finset (Cell A)}

def guarding (a b : Guard A) :=
  a.1 ≠ b.1 ∧ (a.2.1 = true → b.2.1 = true → a.2.2 = b.2.2 → a.1.1 = b.1.1)

def shares (x : Cell A) (a : Guard A) := x.1 = a.1.1 → a.2.1 = true

theorem by_key (h : compatible guarding U) :
    Set.InjOn Prod.fst (U : Set (Guard A)) := by
  intro a ha b hb eq
  exact by_contra fun ne => (h a ha b hb ne).1 eq

theorem guard_cap [Fintype A] (h : compatible guarding U) :
    U.card ≤ Fintype.card A * 2 := by
  have le := card_le_univ (U.image Prod.fst)
  rw [card_image_of_injOn (by_key h)] at le
  simpa using le

abbrev Seats (A : Type) := (A × Bool) ⊕ (Bool × Bool)

def seat (a : Guard A) : Seats A :=
  if a.2.1 then .inr (a.2.2,a.1.2) else .inl a.1

theorem seat_unique (h : compatible guarding U) :
    Set.InjOn seat (U : Set (Guard A)) := by
  intro a ha b hb eq
  apply by_key h ha hb
  unfold seat at eq
  split at eq <;> split at eq
  · rename_i x y
    obtain ⟨one,two⟩ := Prod.mk.inj (Sum.inr.inj eq)
    by_cases ne : a = b
    · rw [ne]
    exact Prod.ext ((h a ha b hb ne).2 x y one) two
  · contradiction
  · contradiction
  exact Sum.inl.inj eq

theorem no_overlap (ok : ∀ x ∈ T, ∀ a ∈ U, shares x a) {a : Guard A} (ha : a ∈ U)
    {x : Cell A} (hx : x ∈ T) (b : Bool) : seat a ≠ .inl (x.1,b) := by
  unfold seat
  split
  · simp
  rename_i inactive
  intro h
  exact inactive (ok _ hx _ ha (congrArg Prod.fst (Sum.inl.inj h)).symm)

theorem guards_pay [Fintype A] (bins : Set.InjOn Prod.fst (T : Set (Cell A)))
    (h : compatible guarding U) (ok : ∀ x ∈ T, ∀ a ∈ U, shares x a) :
    U.card + T.card * 2 ≤ Fintype.card A * 2 + 4 := by
  let put : Guard A ⊕ (Cell A × Bool) → Seats A :=
    Sum.elim seat (fun z => .inl (z.1.1,z.2))
  let D := U.disjSum (T ×ˢ (univ : Finset Bool))
  have inj : Set.InjOn put (D : Set _) := by
    rintro (a|⟨x,i⟩) ha (b|⟨y,j⟩) hb eq <;> simp only [mem_coe,D,
      inl_mem_disjSum,inr_mem_disjSum,mem_product,mem_univ,and_true] at ha hb
    · exact congrArg _ (seat_unique h ha hb eq)
    · exact False.elim (no_overlap ok ha hb j eq)
    · exact False.elim (no_overlap ok hb ha i eq.symm)
    have pair : (x.1,i) = (y.1,j) := Sum.inl.inj eq
    obtain ⟨e,rfl⟩ := Prod.mk.inj pair
    exact congrArg (fun x => Sum.inr (x,i)) (bins ha hb e)
  have bound := card_le_univ (D.image put)
  rw [card_image_of_injOn inj] at bound
  simpa [D,Seats,card_product] using bound

theorem guard_exists [Fintype A] (x y : Cell A) :
    ∃ U : Finset (Guard A), compatible guarding U ∧ U.card = Fintype.card A * 2 ∧
      ∀ a ∈ U, shares x a ∧ shares y a := by
  let tag : A × Bool → Guard A :=
    fun t => (t,decide (x.1 = t.1 ∨ y.1 = t.1),decide (x.1 = t.1))
  have inj : Function.Injective tag := fun _ _ h => congrArg Prod.fst h
  refine ⟨univ.image tag,compatible.image ?_,?_,?_⟩
  · intro a _ b _ ne
    refine ⟨ne,?_⟩
    simp only [tag,decide_eq_true_eq,decide_eq_decide]
    grind
  · rw [card_image_of_injective _ inj]
    simp
  intro a ha
  obtain ⟨p,_,rfl⟩ := mem_image.mp ha
  simp [shares,tag]
  tauto

end Knowing.CliqueBits
