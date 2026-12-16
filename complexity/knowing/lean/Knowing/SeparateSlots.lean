import Knowing.SeparatePools

/-! # Finding one group with a common sparse reply at every slot -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {X Y J I : Type} [Fintype J] {R : J → Finset X}
    {Q : I → X → Y} {a : ℕ}

def shrinkage (J : Type) [Fintype J] (n : ℕ) := (2 * Fintype.card J)^n

theorem slots (Q : I → X → Y) (S : Finset I) (U : Finset X) (a : ℕ)
    (budget : shrinkage J S.card * a ≤ U.card) :
    ∃ R : J → Finset X, (∀ j, R j ⊆ U ∧ a ≤ (R j).card) ∧
      ∀ i ∈ S, separated (Q i) univ R := by
  induction S using Finset.induction_on generalizing a with
  | empty =>
    simp only [shrinkage,card_empty,pow_zero,one_mul] at budget
    exact ⟨fun _ => U,fun _ => ⟨Subset.refl _,budget⟩,by simp⟩
  | @insert i S fresh ih =>
    rw [card_insert_of_notMem fresh,shrinkage,pow_succ,mul_assoc] at budget
    obtain ⟨V,inc,sep⟩ := ih _ budget
    obtain ⟨T,part,new⟩ := separate (Q i) a univ V
      (fun j _ => by rw [card_univ]; exact (inc j).2)
    refine ⟨T,fun j => ⟨(part j (mem_univ _)).1.trans (inc j).1,(part j (mem_univ _)).2⟩,?_⟩
    intro l hl
    rcases mem_insert.mp hl with rfl|m
    · exact new
    exact (sep l m).shrink fun j hj => (part j hj).1

variable [Fintype I]

def clash (Q : I → X → Y) (R : J → Finset X) (A : Finset Y) (j : J) :=
  ∃ i v, v ∈ A ∧ changes (Q i) (R j) v

theorem common (sep : ∀ i, separated (Q i) univ R) (A : Finset Y)
    (many : Fintype.card I * A.card < Fintype.card J) :
    ∃ j, ∀ x ∈ R j, ∀ y ∈ R j, ∀ i, Q i x ∈ A ↔ Q i y ∈ A := by
  have free : ∃ j, ¬clash Q R A j := by
    by_contra! hit
    unfold clash at hit
    choose i v yes vary using hit
    let f := fun j => (i j,(⟨v j,yes j⟩ : ↥A))
    have inj : Function.Injective f := by
      intro j k e
      have e1 : i j = i k := congrArg Prod.fst e
      have e2 : v j = v k := congrArg (fun t => t.2.val) e
      apply sep (i j) j (mem_univ _) k (mem_univ _) (v j) (vary j)
      rw [e1,e2]
      exact vary k
    have bound := Fintype.card_le_of_injective f inj
    rw [Fintype.card_prod,Fintype.card_coe] at bound
    exact many.not_ge bound
  obtain ⟨j,hj⟩ := free
  have move (x) (hx : x ∈ R j) (y) (hy : y ∈ R j) (i) (mem : Q i x ∈ A) :
      Q i y ∈ A := by
    by_contra bad
    exact hj ⟨i,_,mem,⟨x,hx,rfl⟩,y,hy,fun e => bad (e.symm ▸ mem)⟩
  exact ⟨j,fun x hx y hy i => ⟨move x hx y hy i,move y hy x hx i⟩⟩

end Knowing.RoundProof
