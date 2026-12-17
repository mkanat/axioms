import Knowing.CompressionClasses
import Knowing.FormulaSAT

/-! # Uniform NP = coNP consequences for OR and AND distillations -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Computability ComplexityTheory

variable {D : Word → Bool} {R : Related} {f : Encoder} {B : Set Word} {t : ℕ → ℕ}

/-- Same shape as the binary case of the class-wise Fortnow–Santhanam
theorem, using the Formal Conjectures machines throughout. -/
theorem or_compression (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f)
    (ok : ∀ l : List Word, l ≠ [] → Together R l → (f l ∈ B ↔ ∃ a ∈ l, D a = true))
    (bound : Sized unary t)
    (short : ∀ n (l : List Word), l.length = t n → (∀ a ∈ l, a.length ≤ n) →
      Together R l → (f l).length < t n) : NP = coNP := by
  refine promise_compression (b:=true) (B:=B) hard cl fast ?_ bound
    (fun n l size len same _ => short n l size len same)
  intro k u pos rel _
  rw [ok _ (List.ne_nil_of_length_pos (by simpa using pos)) ?_]
  · simp [List.mem_ofFn]
  simpa [Together,List.mem_ofFn] using rel

theorem and_compression (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f)
    (ok : ∀ l : List Word, l ≠ [] → Together R l → (f l ∈ B ↔ ∀ a ∈ l, D a = true))
    (bound : Sized unary t)
    (short : ∀ n (l : List Word), l.length = t n → (∀ a ∈ l, a.length ≤ n) →
      Together R l → (f l).length < t n) : NP = coNP := by
  refine promise_compression (b:=false) (B:=Bᶜ) hard cl fast ?_ bound
    (fun n l size len same _ => short n l size len same)
  intro k u pos rel _
  rw [Set.mem_compl_iff,ok _ (List.ne_nil_of_length_pos (by simpa using pos)) ?_]
  · simp [List.mem_ofFn]
  simpa [Together,List.mem_ofFn] using rel

theorem indiscrete : Classes (fun _ => true) :=
  ⟨⟨fun _ => rfl,fun _ => rfl,fun _ _ => rfl⟩,fixed true,_,constSized 1,
    fun _ => ⟨{[]},by simp,fun _ _ => ⟨[],by simp,rfl⟩⟩⟩

def Distills (D : Word → Bool) (b : Bool) : Prop :=
  ∃ (f : Encoder) (B : Set Word) (s : ℕ → ℕ), E encodeBitChunks f ∧ Sized unary s ∧
    (∀ l, l ≠ [] → (f l ∈ B ↔ ∃ x ∈ l, D x = b)) ∧
    ∀ n l, l ≠ [] → (∀ x ∈ l, x.length ≤ n) → (f l).length ≤ s n

theorem distillation {b : Bool} (hard : IsNPHard raw (language D))
    (h : Distills D b) : NP = coNP := by
  obtain ⟨f,B,s,fast,size,truth,short⟩ := h
  refine promise_compression (b:=b) (B:=B) hard indiscrete fast ?_
    (size.add (constSized 1)) ?_
  · intro k u pos _ _
    rw [truth _ (List.ne_nil_of_length_pos (by simpa using pos))]
    simp [List.mem_ofFn]
  intro n l len le _ _
  exact Nat.lt_succ_of_le (short n l (List.ne_nil_of_length_pos (by rw [len]; exact Nat.succ_pos _)) le)

/-- Including the ordinary binary 3-CNF problem. -/
theorem sat_distillation {b : Bool} (h : Distills FormulaSAT.sat b) : NP = coNP :=
  distillation Tape.formula.complete.2 h

end Knowing.Compression
