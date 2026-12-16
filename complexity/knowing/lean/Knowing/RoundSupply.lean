import Knowing.RoundCertificate

/-! # Refute all but few targets with just one row per leaf -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {X Y Z J I H L : Type} [Fintype Z] [Fintype I] [Fintype J] [Fintype L]
  {a t d : ℕ} {R : Finset X} {test : X → L → Bool}

/-- On a sufficiently large pool, few columns agree everywhere with any one answer. -/
def distinct (test : X → L → Bool) (a t : ℕ) :=
  ∀ R : Finset X, a ≤ R.card → ∀ g : X → Bool,
    (univ.filter fun l => ∀ x ∈ R, g x = test x l).card ≤ t

def volume (J I : Type) [Fintype J] [Fintype I] (d : ℕ) :=
  (shrinkage J (Fintype.card I))^d

def width (J Z : Type) [Fintype J] [Fintype Z] (d : ℕ) :=
  (Fintype.card (J × Z))^d

theorem supply (P : Protocol X Y I Z H) (good : distinct test a t)
    (h : H) (space : volume J I d * a ≤ R.card) :
    ∃ E : Finset L, E.card ≤ width J Z d * t ∧
      ∀ l ∉ E, ∃ T : Tree J Z X d, rows T ⊆ R ∧ Valid P (fun x => test x l) h T := by
  induction d generalizing h R with
  | zero =>
    simp only [volume,pow_zero,one_mul] at space
    refine ⟨_,by simpa only [width,pow_zero,one_mul] using good R space (P.answer h),?_⟩
    intro l hl
    simp only [mem_filter,mem_univ,true_and,not_forall] at hl
    obtain ⟨x,hx,bad⟩ := hl
    exact ⟨x,singleton_subset_iff.mpr hx,bad⟩
  | succ n ih =>
    have budget : shrinkage J (univ : Finset I).card * (volume J I n * a) ≤ R.card := by
      rw [card_univ,← mul_assoc,volume,← pow_succ']
      exact space
    obtain ⟨W,w,sep⟩ := slots (P.query h) univ R _ budget
    choose E size found using fun e : J × Z => ih (P.advance h e.2) (w e.1).2
    refine ⟨univ.biUnion E,?_,?_⟩
    · apply card_biUnion_le.trans
      apply (sum_le_sum fun j _ => size j).trans
      rw [sum_const,card_univ,smul_eq_mul,← mul_assoc,width,width,pow_succ']
    intro l hl
    have free (e) : l ∉ E e := fun m => hl (mem_biUnion.mpr ⟨e,mem_univ _,m⟩)
    choose T sub valid using fun e => found e l (free e)
    have inc (j) : group T j ⊆ W j := by
      intro x hx
      obtain ⟨z,_,hz⟩ := mem_biUnion.mp hx
      exact sub (j,z) hz
    refine ⟨T,?_,fun i => (sep i (mem_univ _)).shrink (fun j _ => inc j),valid⟩
    intro x hx
    obtain ⟨e,_,he⟩ := mem_biUnion.mp hx
    exact (w e.1).1 (sub e he)

theorem certificate [Fintype X] (P : Protocol X Y I Z H) (h : H)
    (good : distinct test a t) (space : volume J I d * a ≤ Fintype.card X)
    (labels : width J Z d * t < Fintype.card L) :
    ∃ l, ∃ T : Tree J Z X d, Valid P (fun x => test x l) h T := by
  obtain ⟨E,small,produce⟩ := supply P good h (R:=univ) (by rw [card_univ]; exact space)
    (J:=J) (d:=d)
  obtain ⟨l,_,no⟩ := exists_mem_notMem_of_card_lt_card
    (show E.card < (univ : Finset L).card by rw [card_univ]; exact small.trans_lt labels)
  obtain ⟨T,_,ok⟩ := produce l no
  exact ⟨l,T,ok⟩

end Knowing.RoundProof
