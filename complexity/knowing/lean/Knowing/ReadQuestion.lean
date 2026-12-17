import Knowing.PackedCNF

/-! # Reading the clauses of each candidate question -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

abbrev read (x : Word) := Tape.formula.read x

theorem yes_iff (x : Word) :
    FormulaSAT.sat x = true ↔ (read x).IsSatisfiable ∧ Tape.formula.valid x = true := by
  simp [FormulaSAT.sat,Codec.counter,read]

theorem fits {x : Word} {n : ℕ} (le : x.length ≤ n) (ok : Tape.formula.valid x = true) :
    (read x).numVars ≤ n := by
  have eq : encodeThreeSAT (read x) = x := of_decide_eq_true ok
  have h := le_length_encodeThreeSAT (read x)
  rw [eq] at h
  exact h.trans le

variable {V : Type} {e : V → Word} {q : V → Word}

theorem read_cost (x : E e q) : Rows e (fun i => (read (q i)).clauses) := by
  let F := fun i => read (q i)
  let n := fun i => (F i).clauses.length
  have len := (x.raw.map Tape.formula.readP).map computableInPolyTime_numClauses_threeSAT
  have y := (x.ix n).raw.map Tape.formula.readP
  have j := (atIndex e n).val.nat
  have a := (y.binary j computableInPolyTime_clauseLit1Var).number
  have b := (y.binary j computableInPolyTime_clauseLit2Var).number
  have c := (y.binary j computableInPolyTime_clauseLit3Var).number
  have p := (y.binary j computableInPolyTime_clauseLit1Pol).bit
  have r := (y.binary j computableInPolyTime_clauseLit2Pol).bit
  have s := (y.binary j computableInPolyTime_clauseLit3Pol).bit
  have l (z : Σ i, Fin (n i)) : z.2.val < (F z.1).clauses.length := z.2.isLt
  have left := a.fin (n:=fun z => (F z.1).numVars) (fun z => by
    change clauseLit1Var (F z.1) z.2.val < _
    rw [clauseLit1Var_of_lt (l z)]
    exact Fin.isLt _)
  have middle := b.fin (n:=fun z => (F z.1).numVars) (fun z => by
    change clauseLit2Var (F z.1) z.2.val < _
    rw [clauseLit2Var_of_lt (l z)]
    exact Fin.isLt _)
  have right := c.fin (n:=fun z => (F z.1).numVars) (fun z => by
    change clauseLit3Var (F z.1) z.2.val < _
    rw [clauseLit3Var_of_lt (l z)]
    exact Fin.isLt _)
  apply of_entries len.number
  apply ((left.pair p).pair ((middle.pair r).pair (right.pair s))).congr
  rintro ⟨i,k⟩
  have lk : k.val < (read (q i)).clauses.length := k.isLt
  simp [clauseLit1Var_of_lt lk,clauseLit2Var_of_lt lk,clauseLit3Var_of_lt lk,
    clauseLit1Pol_of_lt lk,clauseLit2Pol_of_lt lk,clauseLit3Pol_of_lt lk,F]

end Knowing.SATBits
