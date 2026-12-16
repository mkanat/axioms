import Knowing.Objections
import Knowing.AcceptedSheets

/-!
# Two class separations stated as simultaneous lower bounds

Use exactly the same answer sheets in both cases. Each hard batch
consists entirely of negative instances. In the second theorem even
a separate objection for each sheet cannot help.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Batch Feedback Finset
open scoped Classical

def HardLists (cert : Bool) (D : Word → Bool) :=
  ∀ m b : ℕ → ℕ, E unary m → E unary b →
    ∃ t : ℕ → ℕ, E unary t ∧ (∀ n, 0 < t n) ∧
    ∃ X : ∀ n, Fin (t n) → Masks (m n), E unary X ∧ (∀ n, BiasedAtMost (b n) (X n)) ∧
    ∀ A : Objections m, Quick A → SoundSheets D A →
    ∀ limit : ℕ → ℕ, E unary limit → ∀ N, ∃ n ≥ N, ∃ q,
      (∀ i, (q i).length ≤ n) ∧ (∀ i, D (q i) = false) ∧
      ∀ j w, Budget cert (limit n) w → A n w (q,X n j) = true

variable {cert : Bool} {D : Word → Bool}

theorem hard_lists (different : ¬Target cert) : HardLists cert Book.counter := by
  intro m b u t
  obtain ⟨clk,few,count,pos,printed,balanced⟩ := fixedFamily u t
  refine ⟨_,count,pos,_,printed,balanced,?_⟩
  intro A time pass limit cost N
  obtain ⟨n,large,q,size,no,yes⟩ := hard_recurrences different u clk few.bound
    (fun _ => (lengthBits_spec _ _).2.2) time pass cost N
  refine ⟨n,large,q,size,no,fun j w short => ?_⟩
  exact yes _ _ _ short

theorem HardLists.prevent (h : HardLists cert D) (available : NoProofs cert D) : False := by
  obtain ⟨V,b,time,clock,sound,supply⟩ := available
  have pass : SoundSheets D (noTest V) := by
    intro n w q _
    cases h : V (q 0) w with
    | false => simp [noTest,h]
    | true => simp [noTest,h,sound _ _ h]
  obtain ⟨t,_,pos,X,_,bias,all⟩ := h _ _ (fixed 1) (fixed 2)
  obtain ⟨n,_,q,size,no,yes⟩ := all _ (noQuick time) pass b clock 0
  obtain ⟨w,len,valid⟩ := supply n _ (size 0) (no 0)
  have zero (j) : X n j 0 = false := by
    simpa [noTest,valid] using yes j w len
  have bad := bias n {0} (singleton_nonempty _)
  have := pos n
  simp [parity,zero,Pairs.sign] at bad
  omega

theorem hard_lists_iff : HardLists cert Book.counter ↔ ¬Target cert :=
  ⟨fun h yes => h.prevent yes.noProofs,hard_lists⟩

theorem hard_tests_iff : HardLists false Book.counter ↔ P ≠ NP := hard_lists_iff

theorem hard_proofs_iff : HardLists true Book.counter ↔ NP ≠ coNP := hard_lists_iff

end Knowing
