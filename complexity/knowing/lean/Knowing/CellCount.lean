import Knowing.CompletionCount

/-! # Counting the free binary positions of a prescribed set of neighborhood rows -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity
open Matrix

variable {V I : Type} [Fintype V] [Fintype I]

variable {U T : Matrix V I F} {L : Matrix I V F} {b : V → Fin 5}

instance fiberFintype (U T : Matrix V I F) (p : Setting b) : Fintype (Fiber b U T p) :=
  Fintype.ofInjective (fun A : Fiber b U T p => A.val) Subtype.val_injective

def cluster (b : V → Fin 5) (G : Solutions U T) := read b G.val

def clusterEquiv (b : V → Fin 5) (U T : Matrix V I F) (p : Setting b) :
    {A : Solutions U T // cluster b A = p} ≃ Fiber b U T p where
  toFun A := ⟨A.val.val,A.val.property.1,
    fun x => funext fun i => congrArg (fun M => M x i) A.val.property.2,A.property⟩
  invFun A := ⟨⟨Matrix.of A.val,A.property.1,
    Matrix.ext fun x i => congrFun (A.property.2.1 x) i⟩,A.property.2.2⟩
  left_inv _ := rfl
  right_inv _ := rfl

def pieces (h : Rich b U) (T : Matrix V I F) (p : Setting b) :
    Solutions U T ≃ Setting b × Fiber b U T p :=
  (Equiv.sigmaFiberEquiv (fun A : Solutions U T => cluster b A)).symm.trans <|
    (Equiv.sigmaCongrRight fun x =>
      (clusterEquiv b U T x).trans (same_size h T x p).some).trans (Equiv.sigmaEquivProd _ _)

/-- Every individual assignment of the profile edges occurs exactly
2^(binom(n,2) - nk + binom(k+1,2) - e) times. -/
theorem cells (h : Rich b U) (left : L*U=1)
    (ok : Simple (Uᵀ*T)) (p : Setting b) :
    Fintype.card (Fiber b U T p) *
      2^(Fintype.card V * Fintype.card I + Fintype.card (Active b)) =
      2^((Fintype.card V).choose 2 + (Fintype.card I+1).choose 2) := by
  have e := complete_count left ok
  rw [Fintype.card_congr (pieces h T p),Fintype.card_prod] at e
  have count : Fintype.card (Setting b) = 2^(Fintype.card (Active b)) := by
    change Fintype.card (Active b → F) = _
    rw [Fintype.card_fun,ZMod.card]
  rw [count] at e
  rw [pow_add,← e]
  ring

end Parity

end Knowing.GraphCode
