import Knowing.ColorCount

/-! # One uniform count for every feasible color assignment -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity
open Matrix

variable {V I : Type} [Fintype V] [Fintype I]

variable {U T : Matrix V I F} {L : Matrix I V F}

omit [Fintype V] [Fintype I] in
theorem cancel (A D : Matrix V I F) : A+D+D=A := by
  ext x y
  simp [add_assoc,twice]

def project (U : Matrix V I F) (G : Graphs V) : Valid U :=
  ⟨G.val*U,by rw [← Matrix.mul_assoc]; exact G.property.congr U⟩

theorem transport {B : Matrix V I F} (h : L*U=1)
    (t : Simple (Uᵀ*T)) (p : Simple (Uᵀ*B)) :
    Nonempty (Solutions U B ≃ Solutions U T) := by
  have good : Simple (Uᵀ*(B+T)) := by rw [Matrix.mul_add]; exact p.plus t
  obtain ⟨D,s,eq⟩ := (solvable h).mpr good
  refine ⟨⟨fun A => ⟨A.val+D,A.property.1.plus s,?_⟩,
    fun A => ⟨A.val+D,A.property.1.plus s,?_⟩,
    fun A => Subtype.ext (cancel _ _),fun A => Subtype.ext (cancel _ _)⟩⟩
  · rw [Matrix.add_mul,A.property.2,eq,add_comm B T,← add_assoc,add_comm B T,cancel]
  rw [Matrix.add_mul,A.property.2,eq,add_comm _ (B+T),cancel]

def onTarget (U : Matrix V I F) (t : Valid U) :
    {A : Graphs V // project U A = t} ≃ Solutions U t.val where
  toFun A := ⟨A.val.val,A.val.property,congrArg Subtype.val A.property⟩
  invFun A := ⟨⟨A.val,A.property.1⟩,Subtype.ext A.property.2⟩
  left_inv _ := rfl
  right_inv _ := rfl

def decomposition (h : L*U=1) (t : Simple (Uᵀ*T)) :
    Graphs V ≃ Valid U × Solutions U T :=
  (Equiv.sigmaFiberEquiv (project U)).symm.trans <|
    (Equiv.sigmaCongrRight fun B => (onTarget U B).trans (transport h t B.property).some).trans
      (Equiv.sigmaEquivProd _ _)

theorem triangular (k : ℕ) : k*k=k.choose 2+(k+1).choose 2 := by
  rw [Nat.choose_succ_succ',Nat.choose_one_right]
  have h : 2*k.choose 2 + k = k*k := by
    rw [Nat.two_mul_choose_two,Nat.mul_sub,Nat.mul_one]
    exact Nat.sub_add_cancel (by nlinarith)
  change k*k=k.choose 2+(k+k.choose 2)
  omega

theorem valid_rank (h : L*U=1) :
    Fintype.card (Valid U) * 2^((Fintype.card I+1).choose 2) =
      2^(Fintype.card V * Fintype.card I) := by
  have e := valid_count h
  rw [triangular,pow_add,mul_left_comm] at e
  exact Nat.eq_of_mul_eq_mul_left (by positivity) e

theorem complete_count (h : L*U=1) (t : Simple (Uᵀ*T)) :
    Fintype.card (Solutions U T) * 2^(Fintype.card V * Fintype.card I) =
      2^((Fintype.card V).choose 2 + (Fintype.card I+1).choose 2) := by
  have raw := Fintype.card_congr (decomposition h t)
  rw [Fintype.card_prod,graph_count] at raw
  rw [← valid_rank h,pow_add,raw]
  ring

end Parity

end Knowing.GraphCode
