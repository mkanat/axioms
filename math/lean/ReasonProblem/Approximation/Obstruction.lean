import ReasonProblem.Approximation.Supremum

/-! Each sequence in the test has a written maximum and is eventually
constant. Even a single upper estimate to within 1/2 cannot be supplied
uniformly by asking for terms. -/
namespace ReasonProblem.Measure.Switch
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  Script Observe Instructions BinaryRule Name

abbrev Input := Code .num .num

def item (p : Input) (i : Count) := exactRatio (Ratio.whole (eval p i))
def rising (p : Input) := ∀ i j, i ≤ₙ j → eval p i ≤ₙ eval p j
def settled (p : Input) (m : Count) := ∀ i, m ≤ₙ i → eval p i = eval p m

theorem ends {p : Input} {m : Count} (h : rising p) (e : settled p m) :
    Least (item p) (item p m) := by
  refine ⟨?_,fun _ k => k m⟩
  intro i
  apply (exact_le _ _).mpr
  apply (Ratio.whole_le _ _).mpr
  rcases split_order i m with a|a
  · exact h _ _ a.le
  rw [e _ a]
  exact le_self _

theorem rises (m : Count) : rising (jump m) := jump_rises m

theorem stops (m : Count) : settled (jump m) m := by
  intro i e
  rw [jump_one]
  exact (jump_eq _ _).trans ((number_eq _).mpr ((below_iff _ _).mpr e))

theorem here : Least (item blank) zeroName :=
  ends (p := blank) (m := zero) (fun _ _ _ => le_self _) (fun _ _ => rfl)

theorem later (m : Count) : Least (item (jump m)) unitName := by
  have e := ends (rises m) (stops m)
  unfold item at *
  rw [jump_one] at e
  exact e

def atHalf (x : Name) (u : Ratio) :=
  x ≤ₘ exactRatio u ∧ exactRatio u ≤ₘ x +ₘ exactRatio (Ratio.eps one)

theorem different {u v : Ratio} (a : atHalf zeroName u) (b : atHalf unitName v) : u ≠ v := by
  rintro rfl
  have e := ((exact_le _ _).mp
    (b.1.chain (a.2.chain ((exact_add _ _).1)))).chain (Ratio.none_add _).1
  exact (Ratio.finer (before zero)).not_le e

def read (p : Code Stream Two) (a : Input) := ratio (eval p (eval a))

def missedAt (p : Code Stream Two) :=
  own (.thenDo p .left) (eval blank) +ₙ own (.thenDo p .right) (eval blank)

theorem equal_answers (p : Code Stream Two) : read p blank = read p (jump (missedAt p)) := by
  apply congrArg ratio
  exact Prod.ext
    (fixed (.thenDo p .left) _ _ (fun i k => jump_agrees _ i (k.then_le (le_sum _ _))))
    (fixed (.thenDo p .right) _ _ (fun i k => jump_agrees _ i (k.then_le (le_sum_right _ _))))

theorem no_estimate (p : Code Stream Two)
    (ok : ∀ a : Input, Binary (eval a) → rising a → (∃ m, settled a m) →
      ∀ x, Least (item a) x → atHalf x (read p a)) : False :=
  let m := missedAt p
  different (ok blank blank_binary (fun _ _ _ => le_self _) ⟨zero,fun _ _ => rfl⟩ _ here)
    (ok _ (jump_binary m) (rises m) ⟨m,stops m⟩ _ (later m)) (equal_answers p)

theorem no_settling_bound (p : Reader)
    (ok : ∀ a : Input, Binary (eval a) → rising a → (∃ m, settled a m) →
      settled a (Observe.answer p a)) : False := by
  let n := Observe.answer (extent p) blank +ₙ next (Observe.answer p blank)
  have e := fixed_run p blank (jump n) fun i k => jump_agrees _ i (k.then_le (le_sum _ _))
  have lt : Observe.answer p (jump n) <ₙ n := by
    rw [← e]
    exact le_sum_right _ _
  exact no_zero _ ((jump_one n).symm.trans
    ((ok _ (jump_binary n) (rises n) ⟨n,stops n⟩ n lt.le).trans (jump_before _ _ lt)))

end ReasonProblem.Measure.Switch
