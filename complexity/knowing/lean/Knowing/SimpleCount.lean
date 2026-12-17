import Knowing.AlternatingColor

/-! # Splitting two simple graphs and a diagonal out of one square matrix -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity
open Matrix

variable {V I : Type} [Fintype V] [Fintype I]

abbrev Graphs (V : Type) := {A : Matrix V V F // Simple A}

instance graphFintype (V : Type) [Fintype V] : Fintype (Graphs V) := Fintype.ofInjective (fun A : Graphs V => A.val) Subtype.val_injective

theorem all_count (V I : Type) [Fintype V] [Fintype I] :
    Fintype.card (Matrix V I F) = 2^(Fintype.card V * Fintype.card I) := by
  rw [Fintype.card_congr (Matrix.of : (V → I → F) ≃ Matrix V I F).symm,
    Fintype.card_fun,Fintype.card_fun,ZMod.card,← pow_mul,mul_comm]

def upper (A : Matrix V V F) : Matrix V V F :=
  Matrix.of fun x y => if Fintype.equivFin V x < Fintype.equivFin V y then A x y else 0

def half (A : Matrix V V F) : Graphs V :=
  ⟨upper A + (upper A)ᵀ,symm_sum _⟩

def merge (p : Graphs V × Graphs V × (V → F)) : Matrix V V F :=
  let f := Fintype.equivFin V
  Matrix.of fun x y => if f x < f y then p.1.val x y
    else if f y < f x then p.2.1.val x y else p.2.2 x

theorem merge_inverse (A : Matrix V V F) :
    merge (half A,half Aᵀ,fun x => A x x) = A := by
  ext i j
  let f := Fintype.equivFin V
  rcases lt_trichotomy (f i) (f j) with lt|e|gt
  · simp [merge,half,upper,Function.swap,← show f = Fintype.equivFin V from rfl,
      lt,not_lt_of_ge lt.le]
  · have eq := f.injective e
    simp [merge,eq]
  simp [merge,half,upper,Function.swap,← show f = Fintype.equivFin V from rfl,
      gt,not_lt_of_ge gt.le]

theorem halves (p : Graphs V × Graphs V × (V → F)) :
    half (merge p)=p.1 ∧ half (merge p)ᵀ=p.2.1 := by
  let f := Fintype.equivFin V
  constructor <;> apply Subtype.ext <;> ext i j <;>
    rcases lt_trichotomy (f i) (f j) with lt|e|gt
  all_goals first
    | have eq := f.injective e
      simp [eq,half,upper,Function.swap,p.1.property.diag,p.2.1.property.diag]
    | simp [merge,half,upper,Function.swap,← show f = Fintype.equivFin V from rfl,
        lt,not_lt_of_ge lt.le,p.2.1.property.symm j i]
    | simp [merge,half,upper,Function.swap,← show f = Fintype.equivFin V from rfl,
        gt,not_lt_of_ge gt.le,p.1.property.symm j i]

def halvesEquiv (V : Type) [Fintype V] :
    Matrix V V F ≃ Graphs V × Graphs V × (V → F) where
  toFun A := (half A, half Aᵀ, fun x => A x x)
  invFun := merge
  left_inv := merge_inverse
  right_inv p := Prod.ext (halves p).1
    (Prod.ext (halves p).2 (funext fun i => by simp [merge]))

theorem graph_count (V : Type) [Fintype V] :
    Fintype.card (Graphs V) = 2^((Fintype.card V).choose 2) := by
  let n := Fintype.card V
  have eq : n*n = 2*n.choose 2 + n := by
    rw [Nat.two_mul_choose_two,Nat.mul_sub,Nat.mul_one]
    exact (Nat.sub_add_cancel (by nlinarith)).symm
  have count := Fintype.card_congr (halvesEquiv V)
  rw [all_count,Fintype.card_prod,Fintype.card_prod,Fintype.card_fun,ZMod.card,
    ← mul_assoc,eq,pow_add,two_mul,pow_add] at count
  have a := Nat.eq_of_mul_eq_mul_right (by positivity) count
  change Fintype.card (Graphs V) = 2^(n.choose 2)
  exact Nat.mul_self_inj.mp a.symm

end Parity

end Knowing.GraphCode
