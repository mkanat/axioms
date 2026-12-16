import ReasonProblem.Series.Program

/-! A single construction for any search with a written finite test.
At stage k only the first k positions and first k possible witnesses
matter. -/
namespace ReasonProblem.Thirds
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Search where
  check : Count → Count → Bool
  test : CheckedAt .num check

namespace Search
variable (s : Search)

def Appears (i : Count) : Prop := ∃ k, s.check i k = true
def flag (k : Count) (i : Count) := Selection.someBefore k (s.check i)
def current (k : Count) := start (s.flag k) k
def items (k : Count) := Name.exactRatio (s.current k)

theorem early (k i : Count) : s.flag k i = true ↔ ∃ j, j <ₙ k ∧ s.check i j = true :=
  Selection.some_iff _ _

theorem found {i k : Count} (h : s.flag k i = true) : s.Appears i :=
  let ⟨j,_,w⟩ := (s.early _ _).mp h
  ⟨j,w⟩

theorem never {i : Count} (h : ¬s.Appears i) (k : Count) : s.flag k i = false := by
  cases e : s.flag k i
  · rfl
  exact (h (s.found e)).elim

theorem stays {i j : Count} (e : i ≤ₙ j) (n : Count) (h : s.flag i n = true) :
    s.flag j n = true :=
  let ⟨a,k,w⟩ := (s.early _ _).mp h
  (s.early _ _).mpr ⟨a,k.then_le e,w⟩

theorem grows {i j : Count} (e : i ≤ₙ j) : s.current i ≤ᵣ s.current j :=
  (compare (s.stays e) i).chain (contain _ e).1

theorem cap : Bounds s.items Ratio.one :=
  fun _ => (Name.exact_le _ _).mpr (bounded _ _)

def scan : CheckedAt .num s.flag :=
  anyBefore (s := Two) (p := fun u => s.check u.2) (previous .num .num)
    (s.test.after (((last .num .num).extend .num).withOther (last Two .num)))

def program : Writes .num s.current := compile (use .num) s.scan

def sequence : Sequence :=
  let a := s.program.extend .num
  ⟨fun i => (s.items i).reply,both a a,fun i => (s.items i).valid⟩

theorem rising : s.sequence.Rising := fun _ _ e => (Name.exact_le _ _).mpr (s.grows e)

theorem below {k i : Count} (h : s.flag k i = false) :
    s.current k ≤ᵣ left i (start (s.flag k) i) := by
  have e := covered (s.flag k) k (next i)
  rw [finish,extend,h] at e
  exact e

theorem above {k i : Count} (e : i <ₙ k) (h : s.flag k i = true) :
    right i (start (s.flag k) i) ≤ᵣ s.current k := by
  have a := (contain (s.flag k) e).1
  rw [extend,h] at a
  exact a

/-- A weak decision gives the right answer on positive and negative
instances. The positive reply need not supply an index. -/
structure Decision where
  answer : Pattern
  program : Asks .num answer
  yes : ∀ i, s.Appears i → answer i = true
  no : ∀ i, ¬s.Appears i → answer i ≠ true

def Bound (r : Code .num .num) :=
  ∀ i, s.Appears i → s.flag (eval r i) i = true

end Search
end ReasonProblem.Thirds
