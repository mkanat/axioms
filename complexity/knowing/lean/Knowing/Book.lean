import Knowing.Transfer
import Mathlib.Tactic.Ring

/-!
# The actual row tapes

The header consists of the number of original variables and the number of
pairs of selectors. The slots in each row give the three signed consequences.
Positions identify selectors. Original targets use indices below n, Q uses n
and Y_j uses n+1+j. Every token k is printed in unary as 1^k 0.
-/

open Computability ComplexityTheory
namespace Knowing.Book
open Blocks Tape

def sign (b : Bool) : ℕ := cond b 1 0

def slots (f : ThreeSATInstance) (j : ℕ) : List ℕ :=
  let y := f.numVars + 1 + j
  [clauseLit1Var f j, sign (clauseLit1Pol f j),
   clauseLit2Var f j, sign (clauseLit2Pol f j), y, 1,
   y, 0, clauseLit3Var f j, sign (clauseLit3Pol f j), f.numVars, 1]

def tokens (f : ThreeSATInstance) : List ℕ :=
  f.numVars :: f.clauses.length :: (List.range f.clauses.length).flatMap (slots f)

def write (f : ThreeSATInstance) : Word := (tokens f).flatMap encodeUnaryNat

/-- Discard the two private consequences and the request. Validation will
check those fields too, so ignoring any one of them cannot cause acceptance. -/
def recover (s : Word) (j : ℕ) : List ℕ :=
  let t := fun r => nthUnaryToken s (12 * j + r + 2)
  [t 0, t 1, t 2, t 3, t 8, t 9]

def project (s : Word) : Word :=
  encodeUnaryNat (nthUnaryToken s 0) ++
    (List.range (nthUnaryToken s 1)).flatMap fun j => (recover s j).flatMap encodeUnaryNat

def clause (f : ThreeSATInstance) (j : ℕ) : List ℕ :=
  [clauseLit1Var f j, sign (clauseLit1Pol f j),
   clauseLit2Var f j, sign (clauseLit2Pol f j),
   clauseLit3Var f j, sign (clauseLit3Pol f j)]

private theorem block {α : Type} (k : ℕ) (g : α → List ℕ) (h : ∀ a, (g a).length = k)
    (l : List α) (j r : ℕ) (hj : j < l.length) (hr : r < k) :
    (l.flatMap g).getD (k * j + r) 0 = (g l[j]).getD r 0 := by
  induction l generalizing j with
  | nil => simp at hj
  | cons a l ih =>
    cases j with
    | zero =>
      rw [List.flatMap_cons, Nat.mul_zero, zero_add, List.getD_append _ _ _ _ (by rwa [h])]
      rfl
    | succ j =>
      rw [List.flatMap_cons, List.getD_eq_getElem?_getD,
        List.getElem?_append_right (by rw [h, Nat.mul_succ]; omega), h,
        show k * (j + 1) + r - k = k * j + r by rw [Nat.mul_succ]; omega,
        ← List.getD_eq_getElem?_getD, ih j (Nat.lt_of_succ_lt_succ hj)]
      rfl

theorem recover_write (f : ThreeSATInstance) (j : ℕ) (hj : j < f.clauses.length) :
    recover (write f) j = clause f j := by
  have get (r : ℕ) (hr : r < 12) :
      nthUnaryToken (write f) (12 * j + r + 2) = (slots f j).getD r 0 := by
    have inRange : j < (List.range f.clauses.length).length := by simpa
    rw [write, nthUnaryToken_flatMap_encodeUnaryNat, tokens, List.getD_cons_succ,
      List.getD_cons_succ, block 12 _ (fun _ => rfl) _ j r inRange hr, List.getElem_range]
  simp only [recover, get 0 (by decide), get 1 (by decide), get 2 (by decide),
    get 3 (by decide), get 8 (by decide), get 9 (by decide)]
  rfl

theorem by_clause (f : ThreeSATInstance) :
    encodeThreeSAT f = encodeUnaryNat f.numVars ++
      (List.range f.clauses.length).flatMap fun j => (clause f j).flatMap encodeUnaryNat := by
  rw [encodeThreeSAT_def]
  congr 1
  rw [← List.flatMap_map (clause f) (fun l => l.flatMap encodeUnaryNat)]
  let g := fun c : ThreeSATClause f.numVars =>
    [c.1.1.val, sign c.1.2, c.2.1.1.val, sign c.2.1.2, c.2.2.1.val, sign c.2.2.2]
  have e : (List.range f.clauses.length).map (clause f) = f.clauses.map g := by
    apply List.ext_getElem
    · simp
    intro i hi hj
    rw [List.getElem_map, List.getElem_range, List.getElem_map]
    have hx : i < f.clauses.length := by simpa using hj
    simp only [clause, clauseLit1Var_of_lt hx, clauseLit1Pol_of_lt hx,
      clauseLit2Var_of_lt hx, clauseLit2Pol_of_lt hx, clauseLit3Var_of_lt hx,
      clauseLit3Pol_of_lt hx, g]
  rw [e, List.flatMap_map]
  simp only [g, sign, List.flatMap_cons, List.flatMap_nil, List.append_nil, List.append_assoc]

theorem project_write (f : ThreeSATInstance) : project (write f) = encodeThreeSAT f := by
  have zero : nthUnaryToken (write f) 0 = f.numVars := by
    rw [write, nthUnaryToken_flatMap_encodeUnaryNat]
    rfl
  have one : nthUnaryToken (write f) 1 = f.clauses.length := by
    rw [write, nthUnaryToken_flatMap_encodeUnaryNat]
    rfl
  rw [project, zero, one, by_clause]
  congr 1
  apply List.flatMap_congr
  intro j hj
  rw [recover_write f j (List.mem_range.mp hj)]

private theorem flat_length (f : ThreeSATInstance) (m : ℕ) :
    ((List.range m).flatMap fun j => (slots f j).flatMap encodeUnaryNat).length + m =
    ((List.range m).flatMap fun j => (clause f j).flatMap encodeUnaryNat).length +
      m * (3 * f.numVars + 10 + m) := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [List.range_succ, List.flatMap_append, List.flatMap_append,
      List.length_append, List.length_append]
    have step :
        ((slots f m).flatMap encodeUnaryNat).length =
        ((clause f m).flatMap encodeUnaryNat).length + (3 * f.numVars + 10 + 2 * m) := by
      simp only [slots, clause, List.flatMap_cons, List.flatMap_nil, List.length_append,
        length_encodeUnaryNat, List.length_nil]
      omega
    have sum : (m + 1) * (3 * f.numVars + 10 + (m + 1)) =
        m * (3 * f.numVars + 10 + m) + 3 * f.numVars + 11 + 2 * m := by ring
    simp only [List.flatMap_singleton, step, sum]
    omega

theorem write_length (f : ThreeSATInstance) :
    (write f).length = (encodeThreeSAT f).length + 1 +
      f.clauses.length * (3 * f.numVars + 10 + f.clauses.length) := by
  rw [write, tokens, List.flatMap_cons, List.flatMap_cons, List.flatMap_assoc, by_clause]
  simp only [List.length_append, length_encodeUnaryNat]
  have h := flat_length f f.clauses.length
  omega

private theorem slotsP :
    ComputableInPolyTime (encodeProdList encodeThreeSAT unaryUnit) raw
      (fun p => (slots p.1 p.2).flatMap encodeUnaryNat) := by
  have n : ComputableInPolyTime (encodeProdList encodeThreeSAT unaryUnit) unaryUnit
      (fun p => p.1.numVars) := fstP.comp computableInPolyTime_numVars_threeSAT
  have y := unaryP (addP (addP n (constP 1)) sndP)
  have a := appendP (unaryP computableInPolyTime_clauseLit1Var)
    (signP computableInPolyTime_clauseLit1Pol)
  have b := appendP (unaryP computableInPolyTime_clauseLit2Var)
    (signP computableInPolyTime_clauseLit2Pol)
  have d := appendP (unaryP computableInPolyTime_clauseLit3Var)
    (signP computableInPolyTime_clauseLit3Pol)
  have pos := appendP y (constP (encodeUnaryNat 1))
  have neg := appendP y (constP (encodeUnaryNat 0))
  have q := appendP (unaryP n) (constP (encodeUnaryNat 1))
  refine (appendP (appendP a (appendP b pos)) (appendP neg (appendP d q))).of_eq fun p => ?_
  simp only [slots, sign, List.flatMap_cons, List.flatMap_nil, List.append_nil, List.append_assoc]

theorem writeP : ComputableInPolyTime encodeThreeSAT raw write := by
  refine (appendP (unaryP computableInPolyTime_numVars_threeSAT)
    (appendP (unaryP computableInPolyTime_numClauses_threeSAT)
      (computableInPolyTime_numClauses_threeSAT.build_flatMap_bool slotsP))).of_eq fun f => ?_
  rw [write, tokens, List.flatMap_cons, List.flatMap_cons, List.flatMap_assoc]

private theorem partP (r : ℕ) :
    ComputableInPolyTime Tape.index raw
      (fun p => encodeUnaryNat (nthUnaryToken p.1 (12 * p.2 + r + 2))) :=
  unaryP (readP fstP (addP (addP (mulP (constP 12) sndP) (constP r)) (constP 2)))

theorem projectP : ComputableInPolyTime raw raw project := by
  have a : ComputableInPolyTime Tape.index raw
      (fun p => (recover p.1 p.2).flatMap encodeUnaryNat) := by
    refine (appendP (appendP (partP 0) (partP 1))
      (appendP (appendP (partP 2) (partP 3)) (appendP (partP 8) (partP 9)))).of_eq fun p => ?_
    simp only [recover, List.flatMap_cons, List.flatMap_nil, List.append_nil, List.append_assoc]
  have start (r : ℕ) := readP (computableInPolyTime_id raw) (constP r)
  exact appendP (unaryP (start 0)) ((start 1).build_flatMap_bool a)

def codec : Codec where
  print := write
  read := candidate ∘ project
  roundtrip f := by rw [Function.comp_apply, project_write, read_write]
  printP := writeP
  readP := projectP.comp formula.readP

/-- Existence of a lawful negative completion on a canonical tape. -/
def counter := codec.counter

/-- Consistency with a forced positive reply on a canonical tape. -/
def necessary := codec.necessary

theorem counter_spec (s : Word) :
    counter s = true ↔ ∃ f : ThreeSATInstance,
      write f = s ∧ possible f.clauses (fun _ => none) (some false) := by
  simp only [counter, codec.counter_spec, codec.parse_iff]
  rfl

theorem necessary_spec (s : Word) :
    necessary s = true ↔ ∃ f : ThreeSATInstance,
      write f = s ∧ forced f.clauses (fun _ => none) := by
  simp only [necessary, codec.necessary_spec, codec.parse_iff]
  rfl

theorem complete : IsNPComplete raw (language counter) := codec.complete

theorem verifier : counter ∈ NP := codec.verifier

theorem search_iff : P = NP ↔ counter ∈ P := codec.search_iff

theorem forced_iff_p : P = NP ↔ necessary ∈ P := codec.forced_iff_p

theorem short_iff : NP = coNP ↔ necessary ∈ NP := codec.short_iff

/-- The exact outstanding obligation for the negative direction. -/
theorem separation_iff : P ≠ NP ↔ necessary ∉ P := not_congr forced_iff_p

end Knowing.Book
