import Knowing.ApproxCost
import Knowing.OracleCollapse

/-!
# Five equivalent hypotheses

The NP-complete language in these statements is the canonical binary
question of whether an observer book admits a counterexample. A target
of a truth-table reduction need not be in NP or even be decidable.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks
open scoped Classical

def PSelective (A : Word → Bool) :=
  ∃ choose : Word → Word → Word, Point raw choose ∧
    ∀ x y, (choose x y = x ∨ choose x y = y) ∧
      (A x = true ∨ A y = true → A (choose x y) = true)

def selectorSheet (s : Word → Word → Word) (l : List Word) :=
  if l.length = 2 then
    let x := l.getD 0 []
    let y := l.getD 1 []
    if s x y = x then [false,true] else [true,false]
  else []

theorem selector_cost {s : Word → Word → Word} (hs : Point raw s) :
    E encodeBitChunks (selectorSheet s) := by
  let pair := fun l : List Word => l.length = 2
  apply (rowsInput.size.eq (fixed 2)).cases
  · have q := rowsInput.pull Subtype.val (input (Fast.on encodeBitChunks pair))
    have x := read_array q.chunks (fixed 0) (by intro i; rw [i.property]; decide)
    have y := read_array q.chunks (fixed 1) (by intro i; rw [i.property]; decide)
    have test := ((hs.pull _ x).eval y).eq x
    exact (test.choose (fixed [false,true]) (fixed [true,false])).congr fun i => by
      rw [selectorSheet,ite_eq_left i.property]
      rfl
  exact (fixed ([] : Word)).congr fun i => by rw [selectorSheet,ite_eq_right i.property]

theorem PSelective.approx {A : Word → Bool} (h : PSelective A) : BoundedApprox A := by
  obtain ⟨s,time,ok⟩ := h
  refine ⟨2,by decide,_,selector_cost time,fun l len => ?_⟩
  match l with
  | [] => contradiction
  | [_] => simp at len
  | x::y::z::l => simp at len
  | [x,y] =>
    obtain ⟨sel,yes⟩ := ok x y
    by_cases a : s x y = x
    · simp [selectorSheet,a]
      grind
    have b := sel.resolve_left a
    simp [selectorSheet,a]
    grind

theorem empty_selective : PSelective (fun _ => false) :=
  ⟨fun x _ => x,outer raw (fun _ => Word),fun _ _ => by simp⟩

def ReducesToSelective := ∃ A, PSelective A ∧ TruthTable Book.counter A
def ReducesToBounded := ∃ A, BoundedApprox A ∧ TruthTable Book.counter A

theorem selective_of_equal (h : P = NP) : ReducesToSelective :=
  ⟨_,empty_selective,truthTable_of_inP (Book.search_iff.mp h) _⟩

theorem ReducesToSelective.bounded (h : ReducesToSelective) : ReducesToBounded := by
  obtain ⟨A,sel,red⟩ := h
  exact ⟨_,sel.approx,red⟩

theorem ReducesToBounded.list (h : ReducesToBounded) : ListsAnswers Book.counter := by
  obtain ⟨A,app,red⟩ := h
  exact red.transport app.lists

theorem bounded_iff : ReducesToBounded ↔ P = NP :=
  ⟨fun h => equal_of_answers h.list,fun h => (selective_of_equal h).bounded⟩

theorem selective_iff : ReducesToSelective ↔ P = NP :=
  ⟨fun h => bounded_iff.mp h.bounded,selective_of_equal⟩

theorem five :
    (P = NP ↔ ReducesToSelective) ∧
    (P = NP ↔ ReducesToBounded) ∧
    (P = NP ↔ FPparallel = FPlog) ∧
    (P = NP ↔ LogComparable Book.counter) :=
  ⟨selective_iff.symm,bounded_iff.symm,parallel_eq_log_iff.symm,log_comparable_iff.symm⟩

end Knowing
