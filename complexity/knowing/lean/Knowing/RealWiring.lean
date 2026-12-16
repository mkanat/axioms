import Knowing.LocalNoise

/-! # Interpreting the real circuit definition from Cslib Frontier without increasing size -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {k n s t l : ℕ}

def terminals (n : ℕ) : Set (Subsets n → ℝ) :=
  {f | (∃ c, f = fun _ => c) ∨ ∃ i, f = fun W => if i ∈ W then 1 else 0}

theorem stages (C : MonotoneRealCircuit k n s) (m : ℕ) (bound : m ≤ s) :
    ∃ A, Gates k (terminals n) m A ∧ terminals n ⊆ A ∧
      ∀ i : Fin m, (fun W => C.evalPrefix W m bound i) ∈ A := by
  induction m with
  | zero => exact ⟨_,.start,Set.Subset.rfl,fun i => Fin.elim0 i⟩
  | succ m ih =>
    obtain ⟨A,net,src,ready⟩ := ih (Nat.le_of_succ_le bound)
    let z : Fin s := ⟨m,bound⟩
    let f (e : Fin k) (W : Subsets n) : ℝ :=
      match C.gateIn z e with
      | .const c => c
      | .input i => if i ∈ W then 1 else 0
      | .gate i => C.evalPrefix W m (Nat.le_of_succ_le bound) i
    have ok (e : Fin k) : f e ∈ A := by
      unfold f
      cases C.gateIn z e with
      | const c => exact src (Or.inl ⟨c,rfl⟩)
      | input i => exact src (Or.inr ⟨i,rfl⟩)
      | gate i => exact ready i
    have mono : Monotone (C.gateFn z) := fun _ _ h => C.gateMono z _ _ h
    refine ⟨_,.add mono f net ok,src.trans (Set.subset_insert _ _),?_⟩
    intro i
    by_cases lt : i.val < m
    · apply Set.mem_insert_of_mem
      simpa only [MonotoneRealCircuit.evalPrefix,dite_eq_left lt] using (ready ⟨i.val,lt⟩)
    apply Set.mem_insert_iff.mpr
    left
    funext W
    rw [MonotoneRealCircuit.evalPrefix,dite_eq_right lt]
    unfold combine f z
    apply congrArg (C.gateFn ⟨m,bound⟩)
    funext e
    cases C.gateIn ⟨m,bound⟩ e <;> rfl

theorem interpret (C : MonotoneRealCircuit k n s) (τ : ℝ) :
    computes k (terminals n) s (fun W => τ ≤ C.eval W) := by
  obtain ⟨A,net,src,done⟩ := stages C s le_rfl
  refine ⟨A,net,C.eval,?_,τ,fun _ => Iff.rfl⟩
  unfold MonotoneRealCircuit.eval
  generalize C.out = w
  cases w with
  | const c => exact src (Or.inl ⟨c,rfl⟩)
  | input i => exact src (Or.inr ⟨i,rfl⟩)
  | gate i => exact done i

theorem terminal_width (one : 1 ≤ t) (a : Table l → ℝ) (h : a ∈ terminals (hrN 2 l)) :
    thin t (a ∘ padToN (hrN 2 l) : Value (Cells l)) := by
  rcases h with ⟨c,rfl⟩|⟨i,rfl⟩
  · exact ⟨fun _ _ _ => le_rfl,fun _ => ⟨∅,empty_subset _,by simp,le_rfl⟩⟩
  have bit : narrow t (fun Y : Finset (Cells l) => i ∈ padToN (hrN 2 l) Y) :=
    padded one (a:=fun x => i ∈ x) (.inr ⟨i,rfl⟩)
  constructor
  · intro U V sub
    simp only [Function.comp_apply]
    by_cases m : i ∈ padToN (hrN 2 l) U
    · rw [ite_eq_left m,ite_eq_left (bit.1 sub m)]
    rw [ite_eq_right m]
    split <;> norm_num
  intro W
  by_cases m : i ∈ padToN (hrN 2 l) W
  · obtain ⟨T,s,c,hT⟩ := bit.2 W m
    exact ⟨T,s,c,by simp [m,hT]⟩
  refine ⟨∅,empty_subset _,by simp,?_⟩
  simp only [Function.comp_apply,ite_eq_right m]
  split <;> norm_num

end Knowing.Packing.Local
