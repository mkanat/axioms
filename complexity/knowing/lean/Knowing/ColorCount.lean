import Knowing.SimpleCount

/-! # Exact number of possible next parity columns -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity
open Matrix

variable {V I : Type} [Fintype V] [Fintype I]

abbrev Valid (U : Matrix V I F) :=
  {T : Matrix V I F // Simple (Uᵀ*T)}
abbrev Residue (U : Matrix V I F) :=
  {T : Matrix V I F // Uᵀ*T = 0}
abbrev Solutions (U T : Matrix V I F) :=
  {A : Matrix V V F // Simple A ∧ A*U = T}

instance validFintype (U : Matrix V I F) : Fintype (Valid U) :=
  Fintype.ofInjective (fun x : Valid U => x.val) Subtype.val_injective

instance residueFintype (U : Matrix V I F) : Fintype (Residue U) :=
  Fintype.ofInjective (fun x : Residue U => x.val) Subtype.val_injective

instance solutionFintype (U T : Matrix V I F) : Fintype (Solutions U T) :=
  Fintype.ofInjective (fun x : Solutions U T => x.val) Subtype.val_injective

variable {U : Matrix V I F} {L : Matrix I V F}

theorem back (h : L*U=1) (M : Matrix I I F) : Uᵀ*(Lᵀ*M)=M := by
  rw [← Matrix.mul_assoc,← Matrix.transpose_mul,h,Matrix.transpose_one,Matrix.one_mul]

def loose (h : L*U=1) : Matrix V I F ≃ Matrix I I F × Residue U where
  toFun T := (Uᵀ*T,⟨T-Lᵀ*(Uᵀ*T),by rw [Matrix.mul_sub,back h,sub_self]⟩)
  invFun p := p.2.val+Lᵀ*p.1
  left_inv _ := sub_add_cancel _ _
  right_inv p := by
    have first : Uᵀ*(p.2.val+Lᵀ*p.1)=p.1 := by
      rw [Matrix.mul_add,p.2.property,zero_add,back h]
    refine Prod.ext first (Subtype.ext ?_)
    exact show p.2.val+Lᵀ*p.1-Lᵀ*(Uᵀ*(p.2.val+Lᵀ*p.1))=p.2.val by rw [first,add_sub_cancel_right]

def allowed (h : L*U=1) : Valid U ≃ Graphs I × Residue U where
  toFun T := (⟨Uᵀ*T.val,T.property⟩,(loose h T.val).2)
  invFun p := ⟨p.2.val+Lᵀ*p.1.val,by
    rw [Matrix.mul_add,p.2.property,zero_add,back h]
    exact p.1.property⟩
  left_inv _ := Subtype.ext (sub_add_cancel _ _)
  right_inv p := by
    have e := (loose h).apply_symm_apply (p.1.val,p.2)
    have a := congrArg Prod.fst e
    have b := congrArg Prod.snd e
    exact Prod.ext (Subtype.ext a) b

theorem valid_count (h : L*U=1) :
    Fintype.card (Valid U) * 2^(Fintype.card I * Fintype.card I) =
      2^((Fintype.card I).choose 2) * 2^(Fintype.card V * Fintype.card I) := by
  have a := Fintype.card_congr (loose h)
  rw [all_count,Fintype.card_prod,all_count] at a
  rw [Fintype.card_congr (allowed h),Fintype.card_prod,graph_count,a]
  ring

end Parity

end Knowing.GraphCode
