import ReasonProblem.Rules.Least

/-! A new binary variable occupies odd positions. The previous
assignment remains in the even positions. -/
namespace ReasonProblem.BinaryRule
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Observe Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def weave (f g : Count → Count) (i : Count) :=
  if head i then g (rest i) else f (rest i)

theorem weave_no (f g : Count → Count) (i : Count) : weave f g (front false i) = f i := by
  rw [weave,head_front,rest_front]
  rfl

theorem weave_yes (f g : Count → Count) (i : Count) : weave f g (front true i) = g i := by
  rw [weave,head_front,rest_front]
  rfl

theorem woven {f g : Count → Count} (h : Binary f) (k : Binary g) : Binary (weave f g) := by
  intro i
  unfold weave
  cases head i
  · exact h _
  exact k _

theorem rest_le (i : Count) : rest i ≤ₙ i := by
  rcases split i with rfl|⟨j,rfl⟩
  · rw [rest_zero]; exact le_self _
  exact (rest_smaller _).chain (le_next _)

theorem agreement {k : Count} (f : Count → Count) {g g' : Count → Count}
    (e : Agree k g g') : Agree k (weave f g) (weave f g') := by
  intro i h
  unfold weave
  rw [e _ ((rest_le i).then_lt h)]

theorem finite_witness (p : Task) (n : Count) {f g : Count → Count} (h : Binary f)
    (k : Binary g) :
    ∃ a, a <ₙ next (lastRow p n) ∧
      atInput p n (weave f g) = atInput p n (weave f (row a)) :=
  ⟨_,lt_next.mpr (initialRow_le _ _),uniform p n (woven h k)
    (agreement f (initialRow_agrees _ k))⟩

abbrev Streams := Kind.both Stream Stream
abbrev Combined := Kind.both Streams .num

def weaveBody : Makes Combined (fun x => weave x.1.1 x.1.2 x.2) :=
  let i : Code Combined .num := .thenDo .right Written.Examples.halve
  conditional (firstAnswer.after (last Streams .num))
    (written (.fill (.thenDo .left .right) i))
    (written (.fill (.thenDo .left .left) i))

def weaveCode : Code Streams Stream := .keep weaveBody.code

theorem weave_at (f g : Count → Count) (i : Count) :
    eval weaveCode (f,g) i = weave f g i := weaveBody.ok ((f,g),i)

abbrev Extra := Kind.both Request .num

def supplyRow (p : Task) :
    Makes Extra (fun x => atInput p x.1.1 (weave x.1.2 (row x.2))) := by
  let pair : Code Extra Streams :=
    .pair (.thenDo .left .right) (.thenDo .right rowWriting)
  refine ⟨.thenDo (.pair (.thenDo .left .left) (.thenDo pair weaveCode)) p,?_⟩
  intro x
  apply ext p x.1.1 (f := eval weaveCode (x.1.2,eval rowWriting x.2))
  intro i
  erw [weave_at]
  unfold weave
  erw [row_at]

/-- Extend a numerical environment by the reversible pair from the
finite membership paper. -/
def supplyNumber (p : Task) :
    Makes Extra (fun x => atInput p (key x.1.1 x.2) x.1.2) :=
  let k := couple ((previous .num Stream).extend .num) (last Request .num)
  (written p).after (k.withOther ((last .num Stream).extend .num))

end ReasonProblem.BinaryRule
