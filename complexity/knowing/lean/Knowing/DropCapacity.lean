import Knowing.OmitSelector

/-! # The maximum is bounded for every choice of marks -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

variable {I D P R X : Type} [Fintype I] [Fintype D] {k : ℕ}
    {g : I → D → P} {f : I → D → P → P} {mark : Index D → X → I}

abbrev Layer (I D P R X : Type) (k : ℕ) :=
  (Index D × X) ⊕ Choice I D P R k

def lift (U : Index D → X → X → Prop) (f : I → D → P → P) (g : I → D → P)
    (mark : Index D → X → I) (R : Type) (k : ℕ) :
    Layer I D P R X k → Layer I D P R X k → Prop :=
  joined (copies U) (rule g) (fits f g mark)

def amount (I D : Type) [Fintype I] [Fintype D] (k : ℕ) :=
  (Fintype.card (Index D)+Fintype.card I)*k

theorem lift_cap [Nonempty I] {U : Index D → X → X → Prop}
    (cap : ∀ t, Capped (U t) k) (R : Type) :
    Capped (lift U f g mark R k) (amount I D k) := by
  intro W cl
  rw [← W.toLeft_disjSum_toRight,lift,joined_iff] at cl
  obtain ⟨child,select,see⟩ := cl
  rw [← card_toLeft_add_card_toRight,amount,add_mul]
  rcases le_or_gt W.toRight.card (Fintype.card I*k) with small|big
  · have all := on_copies cap univ child (fun _ _ => mem_univ _)
    rw [card_univ] at all
    exact Nat.add_le_add all small
  obtain ⟨t,miss⟩ := exclude select big f mark
  have off : ∀ z ∈ W.toLeft, z.1 ∈ univ.erase t := by
    rintro ⟨i,x⟩ h
    apply mem_erase.mpr
    refine ⟨?_,mem_univ _⟩
    intro eq
    change i = t at eq
    subst i
    obtain ⟨y,hy,no⟩ := miss x
    exact no (see _ h _ hy)
  have low := on_copies cap _ child off
  have high := limit select univ (fun _ _ => mem_univ _)
  rw [card_univ,Fintype.card_option,add_mul,one_mul] at high
  have size : (univ.erase t).card + 1 = Fintype.card (Index D) :=
    (card_erase_add_one (mem_univ t)).trans card_univ
  have := congrArg (· * k) size
  rw [add_mul,one_mul] at this
  omega

end Knowing.RetainedClique
