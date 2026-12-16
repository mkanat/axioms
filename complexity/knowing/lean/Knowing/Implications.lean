import Knowing.NegativeBatches
import Knowing.SingleYes

/-!
# Finding or certifying one implication in a batch of unsatisfiable books

On a batch of negative instances it suffices to refute just one
singleton. An implication is about existence of completions, and
no variable assignment is shared between different instances.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Batch Finset
open scoped Classical

def OneImplication (cert : Bool) (D : Word → Bool) :=
  ∃ m : ℕ → ℕ, E unary m ∧
    Can cert (extra unary (fun n => Requests (m n+1)))
      (fun x => (∀ i, (x.2 i).length ≤ x.1) ∧ (∀ i, D (x.2 i) = false))
      (A:=fun x => Fin (m x.1+1))
      (fun x i => (∀ j, (x.2 j).length ≤ x.1) →
        D (x.2 i) = true → ∃ j, j ≠ i ∧ D (x.2 j) = true)

variable {cert : Bool} {D : Word → Bool}

theorem OneImplication.pattern (h : OneImplication cert D) :
    RefutePattern cert D SingleYes.matrix := by
  obtain ⟨m,clk,run⟩ := h
  let B := fun n => WalshBatch (SingleYes.width (m n+1))
  let a := fun x : Sigma B => SingleYes.sample (m:=m x.1+1) x.2
  have batch := SingleYes.cost (clk.succ.up B) (inner unary B)
  let tag := fun x : Sigma B => (⟨x.1,a x⟩ : Σ n, Requests (m n+1))
  have step := run.pull tag (((outer unary B).pair batch).write)
  let F := fun x : Sigma B => Fin (m x.1+1)
  let answer := fun x (i : F x) => SingleYes.code i.succ
  have time : Point (extra unary B) answer :=
    SingleYes.writeCode ((clk.succ.up B).up F) (j:=fun x => x.2.succ)
      (inner _ F).val.succ
  have useful := step.map (S:=fun x y => (∀ j, (x.2 j).length ≤ x.1) →
      ∃ j, D (x.2 j) ≠ SingleYes.matrix _ (j,y)) time
  refine ⟨_,clk.succ.succ.clog,clk.succ.succ.round.bound,
    (useful ?_).weaken ?_ (fun _ _ x => x)⟩
  · intro x i h le
    by_contra! yes
    have one : D (a x i) = true := by
      rw [show a x i = x.2 (SingleYes.code i.succ) from rfl,
        yes]
      simp [SingleYes.matrix,answer]
    obtain ⟨j,ne,pos⟩ := h (fun _ => le _) one
    change D (x.2 (SingleYes.code j.succ)) = true at pos
    rw [yes] at pos
    exact ne (Fin.succ_injective _ (SingleYes.injective (of_decide_eq_true pos)))
  rintro x ⟨len,dead⟩
  exact ⟨fun _ => len _,fun _ => dead _⟩

theorem Fast.NoProofs.implication (h : NoProofs cert D) : OneImplication cert D := by
  obtain ⟨V,b,time,clk,sound,supply⟩ := h
  let B := fun _ : ℕ => Requests 1
  let W := Proofs (Sigma B)
  have q := (inner unary B).apply (fixed 0)
  have test := (time.pull (fun x : Sigma B => x.2 0) q).up W
  refine ⟨_,fixed 0,fun _ _ => 0,fun x w => V (x.2 0) w,_,fixed 0,
    test.eval (inner _ W),(clk.up B).bound,?_,?_⟩
  · intro x w ok _ yes
    have bad := sound _ _ ok
    rw [bad] at yes
    contradiction
  intro x hp
  exact supply x.1 _ (hp.1 0) (hp.2 0)

theorem implication_iff : OneImplication cert Book.counter ↔ Target cert :=
  ⟨fun h => h.pattern.target SingleYes.time,fun h => h.noProofs.implication⟩

theorem find_implication_iff : OneImplication false Book.counter ↔ P = NP := implication_iff

theorem certify_implication_iff : OneImplication true Book.counter ↔ NP = coNP := implication_iff

end Knowing
