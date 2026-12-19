import ReasonProblem.Series.Program

/-! Given a direct sequence, write a name in the unit interval
separated by an actual pair of replies from every term. There is
no test for equality of arbitrary quantities in the construction. -/
namespace ReasonProblem.Thirds.Escape
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax Measure
  MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable (s : Sequence)

def nextSide (i : Count) (a : Ratio) :=
  Ratio.test ((s.term i).lo (precision i)) (left i a)

def decision {k : Kind} {j : Value k → Count} {x : Value k → Ratio}
    (i : Makes k j) (a : Writes k x) : Asks k (fun u => nextSide s (j u) (x u)) :=
  test (low (s.program.after (i.withOther (fine i)))) (lower i a)

def picked (i : Count) := nextSide s i (follow (nextSide s) i)

def choose : Asks .num (picked s) :=
  let q : Answers .num (fun _ => nextSide s) :=
    decision s (index .num Two) (result .num Two)
  decision s (use .num) (make (b := fun _ => nextSide s) (use .num) q)

def missing : Name := names (choose s)

theorem initial : ∀ i, start (picked s) i = follow (nextSide s) i := by
  apply Attach.every
  · rfl
  intro i h
  rw [extend,follow_next,h]
  rfl

theorem small : missing s ≤ₘ Name.exactRatio Ratio.one :=
  fun i _ => bounded (picked s) i

theorem different (i : Count) :
    (s.term i).hi (precision i) <ᵣ (missing s).lo (next i) ∨
    (missing s).hi (next i) <ᵣ (s.term i).lo (precision i) := by
  let a := follow (nextSide s) i
  let t := s.term i
  have e : start (picked s) (next i) = step i a (picked s i) := by
    rw [extend,initial]
  change t.hi _ <ᵣ start (picked s) (next i) ∨
    start (picked s) (next i) +ᵣ width (next i) <ᵣ t.lo _
  rw [e]
  cases h : picked s i
  · right
    exact Ratio.Lt.of_not_le fun g => Bool.false_ne_true (h.symm.trans ((Ratio.test_iff _ _).mpr g))
  left
  have k : t.lo (precision i) ≤ᵣ left i a := (Ratio.test_iff _ _).mp h
  exact (t.narrow _).then_lt ((k.add (Ratio.refl _)).then_lt (gap_right i a))

theorem apart (i : Count) : s.term i <ₘ missing s ∨ missing s <ₘ s.term i :=
  (different s i).imp (fun e => ⟨_,_,e⟩) (fun e => ⟨_,_,e⟩)

theorem no_list (covers : ∀ x : Name, x ≤ₘ Name.exactRatio Ratio.one → ∃ i, x ≃ₘ s.term i) :
    False := by
  obtain ⟨i,a,b⟩ := covers _ (small s)
  exact (apart s i).elim (fun k => k.not_le a) (fun k => k.not_le b)

end ReasonProblem.Thirds.Escape
