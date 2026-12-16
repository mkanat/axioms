import ReasonProblem.Interpreter.Simulate

/-! A numerical question whose individual positive instances have
finite evidence but whose answer is beyond any one program. -/
namespace ReasonProblem.Simulate
open Current Arithmetic Quantity CollectionOrderSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Test := Kind.both .num .num

def hit (i n : Count) := agrees (trial n i i) (next zero)
def Hit (i : Count) := ∃ n, hit i n = true

def test : Asks Test (fun x => hit x.1 x.2) :=
  let p := previous .num .num
  eq (evaluate (last .num .num) p p) (value Test (next zero))

theorem check_run (i n : Count) :
    content (run test.code (.both (.num i) (.num n))).1 = Sum.inl () ↔
      trial n i i = next zero := by
  have e := (correct (run test.code (.both (.num i) (.num n))).2).symm.trans (test.ok (i,n))
  let read := fun a : Value answerKind => Sum.elim (fun _ => true) (fun _ => false) a
  change _ = reply (hit i n) at e
  rw [e]
  apply Iff.trans _ (agrees_iff _ _)
  change reply (hit i n) = _ ↔ hit i n = _
  cases hit i n
  · exact ⟨fun h => congrArg read h,fun h => (Bool.false_ne_true h).elim⟩
  exact ⟨fun _ => rfl,fun _ => rfl⟩

theorem diagonal (p : Code .num .num) :
    Hit (write p) ↔ eval p (write p) = zero := by
  have e := all_runs p (write p)
  constructor
  · rintro ⟨n,h⟩
    have t := (agrees_iff _ _).mp h
    rcases Returns.safe e n with k|k
    · exact (no_zero _ (t.symm.trans k)).elim
    exact cancel (k.symm.trans t)
  intro h
  obtain ⟨n,a⟩ := Returns.ready e
  exact ⟨n,(agrees_iff _ _).mpr ((a n (le_self _)).trans (congrArg next h))⟩

theorem defeats (p : Code .num .num)
    (yes : Hit (write p) → eval p (write p) ≠ zero)
    (no : ¬Hit (write p) → eval p (write p) = zero) : False :=
  let m : ¬Hit (write p) := fun h => yes h ((diagonal p).mp h)
  m ((diagonal p).mpr (no m))

theorem no_decision {b : Count → Bool} (p : Asks .num b)
    (yes : ∀ i, Hit i → b i = true) (no : ∀ i, ¬Hit i → b i ≠ true) : False := by
  let d := BinaryRule.numeral p
  let i := write d.code
  apply defeats d.code
  · intro h
    have e := (d.ok i).trans ((BinaryRule.number_eq _).mpr (yes i h))
    exact fun k => no_zero _ (e.symm.trans k)
  intro h
  have e := d.ok i
  cases t : b i
  · rw [t] at e
    exact e
  exact (no i h t).elim

theorem no_bound (r : Code .num .num)
    (ok : ∀ i, Hit i → ∃ j, j <ₙ eval r i ∧ hit i j = true) : False :=
  no_decision (anyBefore (s := .num) (p := hit) (written r) test)
    (fun i h => (Selection.some_iff _ _).mpr (ok i h)) (fun i h a =>
      let ⟨j,_,k⟩ := (Selection.some_iff _ (hit i)).mp a
      h ⟨j,k⟩)

theorem no_universal (v : Code Test .num)
    (ok : ∀ (p : Code .num .num) (x : Count), eval v (write p,x) = eval p x) : False := by
  let p : Code .num .num := .step (.thenDo (.pair .use .use) v)
  let i := write p
  have e : eval v (i,i) = next (eval v (i,i)) := ok p i
  exact (before _).ne e

end ReasonProblem.Simulate

namespace ReasonProblem.Simulate
open Current Quantity Script Instructions

theorem no_depth (r : Code Test .num)
    (ok : ∀ (p : Code .num .num) (x : Count),
      trial (eval r (write p,x)) (write p) x ≠ zero) : False := by
  let d := written r
  let v := previousNumber (evaluate d (previous .num .num) (last .num .num))
  apply no_universal v.code
  intro p x
  have e := v.ok (write p,x)
  have h : trial (eval r (write p,x)) (write p) x = next (eval p x) :=
    ((Returns.safe (all_runs p x) _).resolve_left (ok p x))
  exact e.trans ((congrArg prior h).trans (prior_next _))

end ReasonProblem.Simulate
