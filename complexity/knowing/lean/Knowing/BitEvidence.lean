import Knowing.BoardCost

/-! # Soundness on every batch and success on negative batches -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch

abbrev Pack := ThreeSATInstance → Word
abbrev Evidence (d : ℕ) := Bits d × Bits d × Choice d

def agrees (f : Pack) := ∀ F G, f F = f G → (F.IsSatisfiable ↔ G.IsSatisfiable)

/-- The length bound is required only on unsatisfiable formulas.
A fraction K/(K+1) suffices to cover any constant saving. -/
def saves (f : Pack) (K N : ℕ) := ∀ F : ThreeSATInstance, N ≤ F.numVars →
  ¬F.IsSatisfiable → (K+1)*(f F).length ≤ K*F.numVars.choose 3

variable {f : Pack} {n u K N : ℕ}

def select (q : WalshBatch (Width u)) : Questions (Alphabet u) := fun a => q (query a)

def emit (f : Pack) (n : ℕ) (q : WalshBatch (Width u)) (x : Bits (Alphabet u)) :=
  f (formula (board n (select q) x))

def pass (f : Pack) (n : ℕ) (q : WalshBatch (Width u)) (w : Evidence (Alphabet u)) :=
  emit f n q w.1 = emit f n q w.2.1 ∧ allowed w.1 w.2.2 ∧ ¬allowed w.2.1 w.2.2

theorem sound (ok : agrees f) {q : WalshBatch (Width u)} {w : Evidence (Alphabet u)}
    (check : pass f n q w) (fits : ∀ i, (q i).length ≤ n) :
    ∃ z, FormulaSAT.sat (q z) ≠ includes (Width u) (z,target w.2.2) := by
  by_contra! all
  have exactly (a) : FormulaSAT.sat (select q a) = true ↔ w.2.2 a.1 = a.2 := by
    rw [select,all,query_spec]
  have len : ∀ a, (select q a).length ≤ n := fun a => fits _
  obtain ⟨eq,left,right⟩ := check
  exact right ((read_iff len exactly).mp ((ok _ _ eq).mp ((read_iff len exactly).mpr left)))

theorem supply (short : saves f K N) (large : scale K N n ≤ Alphabet u)
    (q : WalshBatch (Width u)) (fits : ∀ i, (q i).length ≤ n)
    (neg : ∀ i, FormulaSAT.sat (q i) = false) :
    ∃ w, pass f n q w := by
  have length (x : Bits (Alphabet u)) : (emit f n q x).length < capacity (Alphabet u) := by
    let F := formula (board n (select q) x)
    have eq : F.numVars = budget (Alphabet u) n := count _ _
    obtain ⟨many,lt⟩ := room large
    have negF : ¬F.IsSatisfiable := no (fun a => fits _) (fun a => neg _)
    have bound := short F (eq.symm ▸ many) negF
    rw [eq] at bound
    exact Nat.lt_of_mul_lt_mul_left (bound.trans_lt lt)
  obtain ⟨x,y,c,eq,left,right⟩ := different _ length
  exact ⟨(x,y,c),eq,left,right⟩

end Knowing.SATBits
