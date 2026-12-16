import ReasonProblem.Logic.Attach

/-! Calculations confined to the two clauses of the Collection numeral.
All induction in this file is the evidence transformation in Attach.
Operations are the existing expression substitutions in Current. -/
namespace ReasonProblem.Arithmetic
open Current Attach

theorem no_zero (x : Count) : next x ≠ zero := by
  intro e
  let leaf := fun t : Count => t.val.eval (fun _ _ => False) (fun _ => True)
  exact (congrArg leaf e).mpr trivial

theorem cancel {x y : Count} (h : next x = next y) : x = y := by
  have e := congrArg Subtype.val h
  exact Subtype.ext (ReasonSpace.Term.joint.inj e).2

theorem split (x : Count) : x = zero ∨ ∃ y, x = next y :=
  every (fun a => a = zero ∨ ∃ y, a = next y) (.inl rfl) (fun y _ => .inr ⟨y,rfl⟩) x

theorem begin_plus (x : Count) : plus zero x = x := rfl
theorem step_plus (x y : Count) : plus (next x) y = next (plus x y) := rfl
theorem begin_times (x : Count) : times zero x = zero := rfl
theorem step_times (x y : Count) : times (next x) y = plus y (times x y) := rfl

theorem end_plus : ∀ x, plus x zero = x :=
  every (fun x => plus x zero = x) rfl fun _ h => congrArg next h

theorem move (y : Count) : ∀ x, plus x (next y) = next (plus x y) :=
  every (fun x => plus x (next y) = next (plus x y)) rfl fun _ h => congrArg next h

theorem commute (x y : Count) : plus x y = plus y x :=
  every (fun a => plus a y = plus y a) (end_plus y).symm
    (fun a h => (congrArg next h).trans (move a y).symm) x

theorem regroup (x y z : Count) : plus (plus x y) z = plus x (plus y z) :=
  every (fun a => plus (plus a y) z = plus a (plus y z)) rfl
    (fun _ h => congrArg next h) x

theorem exchange (x y z : Count) : plus x (plus y z) = plus y (plus x z) :=
  (regroup _ _ _).symm.trans ((congrArg (fun a => plus a z) (commute x y)).trans (regroup _ _ _))

theorem plus_cancel (x : Count) {y z : Count} : plus x y = plus x z → y = z :=
  every (fun a => plus a y = plus a z → y = z) id (fun _ h e => h (cancel e)) x

theorem end_times : ∀ x, times x zero = zero :=
  every (fun x => times x zero = zero) rfl fun _ h => h

theorem move_times (y : Count) : ∀ x, times x (next y) = plus x (times x y) :=
  every (fun x => times x (next y) = plus x (times x y)) rfl fun _ h =>
    congrArg next ((congrArg (plus y) h).trans (exchange _ _ _))

theorem commute_times (x y : Count) : times x y = times y x :=
  every (fun a => times a y = times y a) (end_times y).symm
    (fun a h => (congrArg (plus y) h).trans (move_times a y).symm) x

theorem distribute (x y z : Count) : times (plus x y) z = plus (times x z) (times y z) :=
  every (fun a => times (plus a y) z = plus (times a z) (times y z)) rfl
    (fun a h => (congrArg (plus z) h).trans (regroup z (times a z) _).symm) x

theorem regroup_times (x y z : Count) : times (times x y) z = times x (times y z) :=
  every (fun a => times (times a y) z = times a (times y z)) rfl
    (fun a h => (distribute y (times a y) z).trans (congrArg (plus (times y z)) h)) x

set_option genInjectivity false in
set_option genSizeOf false in
set_option genCtorIdx false in
/-- A comparison gives either an exact match or an explicit positive
remainder on a specified side. -/
inductive Difference (x y : Count) : Type where
  | same : x = y → Difference x y
  | before (z : Count) : plus x (next z) = y → Difference x y
  | after (z : Count) : plus y (next z) = x → Difference x y

def lift {x y : Count} : Difference x y → Difference (next x) (next y)
  | .same e => .same (congrArg next e)
  | .before z e => .before z (congrArg next e)
  | .after z e => .after z (congrArg next e)

def compare : ∀ x y, Difference x y :=
  attach (P := fun x => ∀ y, Difference x y)
    (attach (P := fun y => Difference zero y) (.same rfl) (fun y _ => .before y rfl))
    (fun x h => attach (P := fun y => Difference (next x) y) (.after x rfl)
      (fun y _ => lift (h y)))

theorem not_later (x z : Count) : plus x (next z) ≠ x :=
  fun e => no_zero z (plus_cancel x (e.trans (end_plus x).symm))

def decideEqual (x y : Count) : Decidable (x = y) :=
  match compare x y with
  | .same h => isTrue h
  | .before z h => isFalse (fun e => not_later x z (h.trans e.symm))
  | .after z h => isFalse (fun e => not_later y z (h.trans e))

end ReasonProblem.Arithmetic
