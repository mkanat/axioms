import Knowing.MachineEvents
import Mathlib.Computability.Primrec.List

/-! # The diagonal test at a given stage is primitive recursive -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

open Nat.Partrec
open Primrec

theorem computable_event {r : ℕ → ℕ → Prop} (hr : PrimrecRel r) :
    PrimrecPred (event r) := by
  let next := fun (n k : ℕ) => if r k n then k+1 else k
  have h : Primrec₂ next :=
    Primrec.ite (hr.comp snd fst) (nat_add.comp snd (const 1)) snd
  have done : Primrec (completed r) := by
    apply Primrec.of_eq (nat_rec₁ 0 h)
    intro n
    induction n with
    | zero => rfl
    | succ n ih => simp only [completed,ih,next]
  exact hr.comp done Primrec.id

theorem Verified.finite_check (L : Verified) (pr : Primrec L.machine) :
    PrimrecRel L.ready := by
  let runs := fun (a : ℕ × ℕ × ℕ) => Code.evaln a.2.2 (L.machine a.1) a.2.1
  have r : Primrec runs :=
    Code.primrec_evaln.comp (((snd.comp snd).pair (pr.comp fst)).pair (fst.comp snd))
  have one : PrimrecRel fun i (p : ℕ × ℕ) =>
      ∃ y < p.2, y ∈ Code.evaln p.2 (L.machine i) p.1 := by
    apply PrimrecPred.of_eq (nat_lt.comp (option_getD.comp r (snd.comp snd)) (snd.comp snd))
    rintro ⟨i,k,t⟩
    dsimp [runs]
    cases Code.evaln t (L.machine i) k <;> simp
  apply PrimrecPred.of_eq
    (one.forall_mem_list.comp (list_range.comp (nat_add.comp fst (const 1))) Primrec.id)
  rintro ⟨k,t⟩
  simp [Verified.ready,Nat.lt_succ_iff]

/-- A primitive recursive test with infinitely many successes, but
no listed program bounds the search, even above an arbitrary cutoff. -/
theorem Verified.beyond (L : Verified) (pr : Primrec L.machine) :
    PrimrecPred (event L.ready) ∧ often (event L.ready) ∧
      ∀ i lo, ∃ k ≥ lo, ∃ y ∈ Code.eval (L.machine i) k, ¬L.ready k y := by
  refine ⟨computable_event (L.finite_check pr),L.frequent,?_⟩
  intro i lo
  obtain ⟨y,h⟩ := L.halts i (i+lo)
  exact ⟨i+lo,by omega,y,h,L.late (by omega) h⟩

end Knowing.Provability
