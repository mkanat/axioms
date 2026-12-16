import Knowing.PatternClass
import Knowing.NarrowList

/-!
# Exclude a vector with at most one yes

Use 0 to mean all no, and j+1 to mean yes only at j. The number m
of positions can be any unary polynomial-time function of the length
cutoff. The program must handle every tuple, repetitions included.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Batch Finset
open scoped Classical

def SingleYes (D : Word → Bool) :=
  ∃ m : ℕ → ℕ, E unary m ∧ ∃ R : ∀ n, Requests (m n) → Fin (m n+1), Point unary R ∧
    ∀ n q, (∀ i, (q i).length ≤ n) →
      ∃ i, D (q i) ≠ decide (i.succ = R n q)

namespace SingleYes

def matrix : Patterns := fun _ p => decide (p.1 = p.2)

theorem time : Point unary matrix := by
  have d := inner unary (fun k => Masks k × Masks k)
  exact (d.fst.eq d.snd).decide

def width (m : ℕ) := Nat.clog 2 (m+1)

def index {m : ℕ} (i : Fin (m+1)) : Fin (Fintype.card (Masks (width m))) :=
  ⟨i.val,i.isLt.trans_le (by
    simp only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool]
    exact Nat.le_pow_clog (by decide) _)⟩

def code {m : ℕ} (i : Fin (m+1)) : Masks (width m) := orderAll _ (index i)

theorem injective {m : ℕ} : Function.Injective (code (m:=m)) := by
  intro i j same
  have e := (orderAll _).injective same
  have h := congrArg Fin.val e
  exact Fin.ext h

variable {I : Type} {e : I → Word} {m : I → ℕ}

theorem writeCode (h : E e m) {j : ∀ i, Fin (m i+1)} (g : E e j) :
    E e (fun i => code (j i)) := by
  have u := h.succ.clog.masks h.succ.round.bound
  exact u.atNumber (g.val.fin (n:=fun i => Fintype.card (Masks (width (m i))))
    (fun i => (index (j i)).isLt))

def sample {m : ℕ} (q : WalshBatch (width m)) : Requests m :=
  fun i => q (code i.succ)

theorem cost (h : E e m) {q : ∀ i, WalshBatch (width (m i))} (g : E e q) :
    E e (fun i => sample (q i)) := by
  have i := atIndex e m
  have a : E (indexed e m) (fun x => x.2.succ) := i.val.succ
  exact functions h ((g.ix m).apply (writeCode (h.ix m) a))

variable {D : Word → Bool}

theorem patterns (h : SingleYes D) : PatternComparable D matrix := by
  obtain ⟨m,clk,R,out,ok⟩ := h
  let B := fun n => WalshBatch (width (m n))
  have q := cost (clk.up B) (inner unary B)
  have read := (out.up B).eval q
  refine ⟨_,clk.succ.clog,clk.succ.round.bound,fun n q => code (R n (sample q)),
    writeCode (clk.up B) read,fun n q len => ?_⟩
  obtain ⟨i,no⟩ := ok n (sample q) (fun i => len _)
  refine ⟨code i.succ,fun e => no (e.trans ?_)⟩
  rw [matrix,Bool.eq_iff_iff,decide_eq_true_eq,decide_eq_true_eq]
  exact injective.eq_iff

theorem easy (h : D ∈ P) : SingleYes D := by
  let Q := fun _ : ℕ => Requests 1
  let R := fun (_ : ℕ) (q : Requests 1) => if D (q 0) then (0 : Fin 2) else 1
  have b := ((inner unary Q).apply (fixed 0)).runBool h
  refine ⟨_,fixed 1,R,b.test.choose (fixed 0) (fixed 1),fun _ q _ => ⟨0,?_⟩⟩
  unfold R
  cases D (q 0) <;> decide

end SingleYes

theorem single_yes_iff : SingleYes Book.counter ↔ P = NP :=
  ⟨fun h => equal_of_outputs (h.patterns.outputs SingleYes.time),
    fun h => SingleYes.easy (Book.search_iff.mp h)⟩

end Knowing
