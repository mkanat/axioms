import Knowing.Book

/-! # The language of extendible prefixes

Both the input and the witness are concrete tapes. Tests for the formula
and for agreement with the given initial segment have TM2 polynomial bounds.
-/

open Computability ComplexityTheory
namespace Knowing.Extension
open Blocks

abbrev Input := ThreeSATInstance × Word
abbrev enc := encodeProdList encodeThreeSAT raw

def bits {n : ℕ} (v : Fin n → Bool) : Word := (List.finRange n).map v

@[simp] theorem length_bits {n : ℕ} (v : Fin n → Bool) : (bits v).length = n := by
  simp [bits]

theorem at_bit {n : ℕ} (v : Fin n → Bool) (i : Fin n) :
    (bits v).getD i.val false = v i := by
  rw [bits,List.getD_eq_getElem?_getD,List.getElem?_map]
  simp

def accepts (F : ThreeSATInstance) (w : Word) :=
  (List.range F.clauses.length).all fun j =>
    (w.getD (clauseLit1Var F j) false == clauseLit1Pol F j) ||
    (w.getD (clauseLit2Var F j) false == clauseLit2Pol F j) ||
    (w.getD (clauseLit3Var F j) false == clauseLit3Pol F j)

theorem acceptsP : ComputableInPolyTime enc encodeBool
    (fun q => accepts q.1 q.2) := by
  have question : ComputableInPolyTime (encodeProdList enc unaryUnit)
      (encodeProdList encodeThreeSAT unaryUnit) (fun q => (q.1.1,q.2)) :=
    (fstP.comp fstP).prodMk sndP
  have w : ComputableInPolyTime (encodeProdList enc unaryUnit) raw
      (fun q => q.1.2) := fstP.comp sndP
  have a := (getP w (question.comp computableInPolyTime_clauseLit1Var)).beq_bool
    (question.comp computableInPolyTime_clauseLit1Pol)
  have d := (getP w (question.comp computableInPolyTime_clauseLit2Var)).beq_bool
    (question.comp computableInPolyTime_clauseLit2Pol)
  have e := (getP w (question.comp computableInPolyTime_clauseLit3Var)).beq_bool
    (question.comp computableInPolyTime_clauseLit3Pol)
  exact (fstP.comp computableInPolyTime_numClauses_threeSAT).forall_lt ((a.or d).or e)

theorem accepts_iff (F : ThreeSATInstance) (w : Word) :
    accepts F w = true ↔ ∀ c ∈ F.clauses,
      c.Satisfies (fun i => w.getD i.val false) := by
  simp only [accepts,List.all_eq_true,List.mem_range,Bool.or_eq_true,beq_iff_eq]
  constructor
  · intro h c hc
    obtain ⟨j,hj,rfl⟩ := List.getElem_of_mem hc
    have u := h j hj
    simp only [clauseLit1Var_of_lt hj,clauseLit1Pol_of_lt hj,
      clauseLit2Var_of_lt hj,clauseLit2Pol_of_lt hj,
      clauseLit3Var_of_lt hj,clauseLit3Pol_of_lt hj] at u
    exact (or_assoc ..).mp u
  intro h j hj
  simp only [clauseLit1Var_of_lt hj,clauseLit1Pol_of_lt hj,
    clauseLit2Var_of_lt hj,clauseLit2Pol_of_lt hj,
    clauseLit3Var_of_lt hj,clauseLit3Pol_of_lt hj]
  exact (or_assoc ..).mpr (h _ (List.getElem_mem hj))

def agrees (w s : Word) := ∀ i < s.length, w.getD i false = s.getD i false

def Works (F : ThreeSATInstance) (s : Word) (v : Fin F.numVars → Bool) :=
  (∀ c ∈ F.clauses, c.Satisfies v) ∧ agrees (bits v) s

def can (F : ThreeSATInstance) (s : Word) := s.length ≤ F.numVars ∧ ∃ v, Works F s v

def check (q : Input × Word) :=
  decide (q.1.2.length ≤ q.1.1.numVars) && decide (q.2.length = q.1.1.numVars) &&
    accepts q.1.1 q.2 &&
    (List.range q.1.2.length).all fun i => q.2.getD i false == q.1.2.getD i false

theorem checkP : ComputableInPolyTime (encodeProdList enc raw) encodeBool check := by
  let e := encodeProdList enc raw
  have F : ComputableInPolyTime e encodeThreeSAT (fun q => q.1.1) := fstP.comp fstP
  have s : ComputableInPolyTime e raw (fun q => q.1.2) := fstP.comp sndP
  have len := Tape.eqP (sndP.comp lengthP) (F.comp computableInPolyTime_numVars_threeSAT)
  have short := ((s.comp lengthP).prodMk (F.comp computableInPolyTime_numVars_threeSAT)).comp
    computableInPolyTime_le_unary
  have sat := (F.prodMk sndP).comp acceptsP
  have test : ComputableInPolyTime (encodeProdList e unaryUnit) encodeBool
      (fun p => p.1.2.getD p.2 false == p.1.1.2.getD p.2 false) :=
    (getP (fstP.comp sndP) sndP).beq_bool (getP (fstP.comp s) sndP)
  exact ((short.and len).and sat).and ((s.comp lengthP).forall_lt test)

theorem extendible : InNP enc {q | can q.1 q.2} := by
  refine inNP_iff.mpr ⟨Polynomial.X,check,checkP,?_⟩
  rintro ⟨F,s⟩
  simp only [Set.mem_ofPred_eq,Polynomial.eval_X,check,Bool.and_eq_true,decide_eq_true_eq,
    List.all_eq_true,List.mem_range,beq_iff_eq,accepts_iff]
  constructor
  · rintro ⟨le,v,h,a⟩
    have eq : (fun i : Fin F.numVars => (bits v).getD i.val false) = v := funext (at_bit v)
    refine ⟨bits v,?_,⟨⟨le,length_bits v⟩,by rwa [eq]⟩,a⟩
    have := le_length_encodeThreeSAT F
    simp [enc,encodeProdList_apply]
    omega
  rintro ⟨w,_,⟨⟨le,len⟩,sat⟩,a⟩
  let v := fun i : Fin F.numVars => w.getD i.val false
  have eq : bits v = w := by
    apply List.ext_getElem
    · simp [len]
    intro i hi hk
    simp [bits,v,List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hk]
  exact ⟨le,v,sat,by rwa [eq]⟩

end Knowing.Extension
