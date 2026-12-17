import ReasonProblem.FiniteRecord.Mesh
import ReasonProblem.FiniteRecord.Rational
import ReasonProblem.FiniteRecord.Enumeration

/-! A grid certificate can actually be checked given the finitely
many fixed forms and the computed coefficients of a new one. -/
namespace ReasonProblem.FiniteRecord
open Classical
variable {X Y I : Type} [Primcodable X] [Primcodable Y]

structure Presented (f : X → Form I) : Prop where
  constant : Calc fun x => ((f x).c:ℝ)
  weight : ∀ i, Calc fun x => ((f x).w i:ℝ)

namespace Presented
variable {f : X → Form I}

theorem fixed (e : Form I) : Presented fun _ : X => e :=
  ⟨Calc.rat _,fun _ => Calc.rat _⟩

theorem comp {v : Y → X} (h : Presented f) (c : Computable v) :
    Presented fun y => f (v y) :=
  ⟨h.constant.comp c,fun i => (h.weight i).comp c⟩

theorem neg (h : Presented f) : Presented fun x => (f x).neg :=
  ⟨h.constant.neg.change (by simp [Form.neg]),fun i =>
    (h.weight i).neg.change (by simp [Form.neg])⟩

variable [Fintype I]

theorem value {v : X → Frame I} (h : Presented f)
    (cv : ∀ i, Calc fun x => v x i) : Calc fun x => (f x).val (mat (v x)) := by
  have a (i j : I) : Calc fun x => mat (v x) i j := by
    simp only [entry]
    exact Calc.sum Finset.univ (u := fun x k => v x (i,k)*v x (j,k))
      (fun k => (cv _).mul (cv _))
  exact h.constant.add (Calc.sum Finset.univ
    (u := fun x i => ((f x).w i:ℝ)*mat (v x) i.1 i.2) (fun i => (h.weight i).mul (a _ _)))

theorem cost (h : Presented f) (K : ℕ) : Calc fun x => (f x).bound K := by
  have k : Calc (fun _ : X => Fintype.card I * (2*(K:ℝ))) :=
    (Calc.nat (Computable.const _)).mul
      (((Calc.rat 2).change (g := fun _ : X => (2:ℝ)) (by simp)).mul
        (Calc.nat (Computable.const _)))
  exact (Calc.sum Finset.univ (u := fun x i => |((f x).w i:ℝ)|)
    (fun i => (h.weight i).absolute)).mul k

theorem trial {v : X → Frame I} {n : X → ℕ} (h : Presented f)
    (cv : ∀ i, Calc fun x => v x i) (cn : Computable n) (K : ℕ) :
    ComputablePred fun x => (f x).bound K < (f x).val (mat (v x))*((n x:ℝ)+1) :=
  (h.cost K).lt ((h.value cv).mul ((Calc.nat cn).add Calc.one))

theorem check (h : Presented f) (fs : List (Form I)) (K : ℕ) :
    ComputablePred fun a : X × ℕ => cert (f a.1 :: fs) K a.2 := by
  have b : Computable (fun a : X × ℕ => size K a.2) :=
    plus (times (Computable.const _) (plus Computable.snd (Computable.const _)))
      (Computable.const _)
  refine grid (P := fun a u => enough (f a.1 :: fs) K a.2 (mesh K a.2 u)) b ?_
  intro Y _ a u ca cu
  have cn := Computable.snd.comp ca
  let v := fun y => mesh K (a y).2 (u y)
  have cv (i) : Calc fun y => v y i := by
    apply (((Calc.nat (cu i)).div_nat (Computable.succ.comp cn) (fun _ => Nat.succ_pos _)).sub
      (Calc.nat (Computable.const K))).change
    simp [v,mesh]
  have z := (h.comp (Computable.fst.comp ca)).trial cv cn K
  have g := some_in fs (f := fun y e => e.bound K < e.val (mat (v y))*((a y).2+1:ℝ))
    (fun e => (fixed e).trial cv cn K)
  apply (either z g).of_eq
  intro y
  simp [v,enough]

end Presented
end ReasonProblem.FiniteRecord
