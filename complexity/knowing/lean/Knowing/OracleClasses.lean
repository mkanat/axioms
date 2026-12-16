import Knowing.LogWidth

/-!
# Two oracle function classes on binary words

A parallel computation prepares all queries before seeing any answers.
A logarithmic computation may read the previous answers. Its budget is
computed from the input, with padding queries allowed. The input and
the transcript are available to the final computation. Every preparation,
query and output procedure has a polynomial clock on all binary inputs.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks

abbrev BinaryFunction := Word → Word
abbrev Processor := Word → Word → Word

def FP : Set BinaryFunction := {f | ComputableInPolyTime raw raw f}

def FPparallel : Set BinaryFunction :=
  {f | ∃ D ∈ NP, ∃ q : Word → List Word, Rows raw q ∧
    ∃ post : Processor, Point raw post ∧ ∀ x, f x = post x ((q x).map D)}

def replyStep (D : Word → Bool) (ask : Processor) (x t : Word) :=
  t ++ [D (ask x t)]

def transcript (D : Word → Bool) (ask : Processor) (x : Word) (j : ℕ) :=
  (replyStep D ask x)^[j] []

@[simp] theorem length_transcript (D : Word → Bool) (ask : Processor) (x : Word) (j : ℕ) :
    (transcript D ask x j).length = j := by
  induction j with
  | zero => rfl
  | succ j ih =>
    rw [transcript,Function.iterate_succ_apply',replyStep,List.length_append]
    exact congrArg (· + 1) ih

def FPlog : Set BinaryFunction :=
  {f | ∃ D ∈ NP, ∃ n : Word → ℕ, E raw n ∧
    (∃ c : ℕ, ∀ x, n x ≤ c * logWidth x.length) ∧
    ∃ ask post : Processor, Point raw ask ∧ Point raw post ∧
      ∀ x, f x = post x (transcript D ask x (n x))}

namespace Fast
open Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {D : Word → Bool} {l : I → List Word}

theorem Rows.chunks (h : Rows e l) : E e (fun i => encodeBitChunks (l i)) := by
  simpa only [pack,show (put : Word → Word) = id from rfl,List.map_id] using h.write

theorem rowsInput : Rows encodeBitChunks (fun q => q) := by
  simpa only [Rows,pack,show (put : Word → Word) = id from rfl,List.map_id] using input encodeBitChunks

theorem totalRows : ∃ g : Word → List Word, Rows raw g ∧ ∀ l, g (encodeBitChunks l) = l := by
  obtain ⟨read,time,spec⟩ := decoder
  have rows : Rows raw read := by
    have data : E raw (fun i => encodeBitChunks (read i)) := by
      obtain ⟨M⟩ := time
      exact ⟨fun i => encodeBitChunks (read i),⟨{M with outputsFun := fun x => M.outputsFun x}⟩,
        fun _ => rfl⟩
    simpa only [Rows,pack,show (put : Word → Word) = id from rfl,List.map_id] using data
  exact ⟨_,rows.take (rows.size.sub (fixed 1)),fun l => by simp [spec]⟩

theorem E.runBool {w : I → Word} (h : E e w) (a : D ∈ P) : E e (fun i => D (w i)) :=
  (h.raw.map ((decide_iff D).mp a)).bit

theorem Rows.toBits {f : Word → Bool} (h : Rows e l)
    (body : E (indexed e (fun i => (l i).length)) (fun x => f ((l x.1).get x.2))) :
    E e (fun i => (l i).map f) := by
  have b := bits (f:=fun i j => f ((l i).get j)) h.size body
  exact b.congr fun _ => by rw [← Function.comp_def,← List.map_ofFn,List.ofFn_get]

theorem Rows.answers (h : Rows e l) (a : D ∈ P) : E e (fun i => (l i).map D) :=
  h.toBits (h.entry.runBool a)

theorem assignment_word {n : ℕ} (w : Word) (len : w.length = n) :
    ∃ x : Bits n, assignment x = w := by
  refine ⟨univ.filter (fun j => w.getD j.val false),?_⟩
  apply List.ext_getElem
  · simp [assignment,len]
  intro j _ hj
  simp [assignment,List.getD_eq_getElem?_getD,hj]

theorem log_budget {n : Word → ℕ} {c : ℕ} (h : ∀ w, n w ≤ c * logWidth w.length) :
    Sized raw (fun w => 2^(n w)) := by
  have u := ((sized_input raw).add (constSized 2)).pow 2
  apply (u.pow c).le
  intro w
  apply (Nat.pow_le_pow_right (by decide : 0 < 2) (h w)).trans
  rw [mul_comm c,pow_mul]
  exact Nat.pow_le_pow_left (log_double _) _

end Fast
end Knowing
