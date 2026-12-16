import Knowing.Extend

/-! # Iterating a one-bit decision on the actual machine model

The decision is constrained only when the two next prefixes have
different answers. Its time bound is required on all inputs.
-/

open Computability ComplexityTheory PaperLib.Computability.Complexity
namespace Knowing.Extension
open Blocks

abbrev Rule := Input → Bool

def Correct (a : Rule) :=
  ∀ (F : ThreeSATInstance) (s : Word), s.length < F.numVars → ∀ b, can F (s++[b]) → ¬can F (s++[!b]) → a (F,s) = b

variable {a : Rule}

theorem next {F : ThreeSATInstance} {s : Word} (le : s.length < F.numVars)
    (h : can F s) : ∃ b, can F (s++[b]) := by
  obtain ⟨_,v,sat,fit⟩ := h
  let w := bits v
  refine ⟨w.getD s.length false,by simp; omega,v,sat,?_⟩
  intro i hi
  simp only [List.length_append,List.length_singleton] at hi
  rcases lt_or_eq_of_le (show i ≤ s.length by omega) with e|e
  · rw [List.getD_append _ _ _ _ e]
    exact fit i e
  subst i
  rw [List.getD_eq_getElem?_getD,List.getD_eq_getElem?_getD,
    List.getElem?_append_right (le_refl _),Nat.sub_self]
  rfl

theorem advance (h : Correct a) {F : ThreeSATInstance} {s : Word}
    (le : s.length < F.numVars) (e : can F s) : can F (s++[a (F,s)]) := by
  obtain ⟨b,w⟩ := next le e
  by_cases d : can F (s++[!b])
  · cases eq : a (F,s) <;> cases b <;> assumption
  rwa [h _ _ le b w d]

def step (a : Rule) (q : (ThreeSATInstance × ℕ) × Word) := q.2 ++ [a (q.1.1,q.2)]

def build (a : Rule) (F : ThreeSATInstance) (j : ℕ) :=
  iterUnary (step a) (fun _ => []) F j

theorem succ (F : ThreeSATInstance) (j : ℕ) :
    build a F (j+1) = build a F j ++ [a (F,build a F j)] := rfl

@[simp] theorem length_build (F : ThreeSATInstance) (j : ℕ) :
    (build a F j).length = j := by
  induction j with
  | zero => rfl
  | succ j ih => simp [succ,ih]

theorem retains (h : Correct a) (F : ThreeSATInstance) (sat : F.IsSatisfiable)
    (j : ℕ) (le : j ≤ F.numVars) : can F (build a F j) := by
  induction j with
  | zero =>
    obtain ⟨v,p⟩ := sat
    exact ⟨Nat.zero_le _,v,p,by change agrees _ []; simp [agrees]⟩
  | succ j ih =>
    rw [succ]
    exact advance h (by simpa using le) (ih (by omega))

def search (a : Rule) (F : ThreeSATInstance) := build a F F.numVars

theorem decide_formula (h : Correct a) (F : ThreeSATInstance) :
    F.IsSatisfiable ↔ accepts F (search a F) = true := by
  rw [accepts_iff]
  constructor
  · intro sat
    obtain ⟨_,v,d,e⟩ := retains h F sat F.numVars le_rfl
    have eq : (fun i : Fin F.numVars => (search a F).getD i.val false) = v := by
      funext i
      exact (e i.val (by rw [length_build]; exact i.isLt)).symm.trans (at_bit _ _)
    rwa [eq]
  exact fun k => ⟨_,k⟩

theorem searchP (time : ComputableInPolyTime enc encodeBool a) :
    ComputableInPolyTime encodeThreeSAT raw (search a) := by
  let t := encodeProdList (encodeProdList encodeThreeSAT unaryUnit) raw
  have input : ComputableInPolyTime t enc (fun q => (q.1.1,q.2)) :=
    (fstP.comp fstP).prodMk sndP
  have single : ComputableInPolyTime t raw (fun q => [a (q.1.1,q.2)]) :=
    ((input.comp time).prodMk (constP [])).comp computableInPolyTime_list_cons
  have loop : ComputableInPolyTime t raw (step a) := appendP sndP single
  refine computableInPolyTime_numVars_threeSAT.iterate_unary (constP []) loop Polynomial.X ?_
  intro F j hj
  change (build a F j).length ≤ _
  rw [length_build,Polynomial.eval_X]
  exact hj.trans (le_length_encodeThreeSAT F)

theorem collapse (time : ComputableInPolyTime enc encodeBool a) (h : Correct a) :
    P = NP := by
  rw [class_iff,pEqNP_iff_inP_threeSATLanguage]
  exact ⟨_,decide_formula h,((computableInPolyTime_id _).prodMk (searchP time)).comp acceptsP⟩

theorem select (e : P = NP) : ∃ a, ComputableInPolyTime enc encodeBool a ∧
    ∀ F s, a (F,s) = true ↔ ¬can F (s++[false]) := by
  obtain ⟨v,h,time⟩ := (class_iff.mp e enc _ extendible).compl
  have input : ComputableInPolyTime enc enc (fun q => (q.1,q.2++[false])) :=
    fstP.prodMk (appendP sndP (constP [false]))
  exact ⟨_,input.comp time,fun F s => (h (F,s++[false])).symm⟩

end Knowing.Extension
