import ReasonProblem.Reading.Layout

/-! From untrusted marks to runnable instructions. -/
namespace ReasonProblem.Reading
open Written Script Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {k : Kind}

def asProof (q : Claim Closed Empty k) (w : List Bool) : Option (Source q) :=
  match unpack w with
  | none => none
  | some t =>
    match check closed t with
    | none => none
    | some r =>
      if e : matchTree (write closed r.1.2) (write closed q) = true then
        some (changeGoal (distinguishes closed r.1 ⟨_,q⟩ (same _ _ e)) r.2)
      else none

theorem gives_proof (q : Claim Closed Empty k) (w : List Bool) :
    (asProof q w).isSome = test (write closed q) w := by
  unfold asProof test
  cases e : unpack w with
  | none => rfl
  | some t =>
    change (match check closed t with
      | none => none
      | some r =>
        if h : matchTree (write closed r.1.2) (write closed q) = true then
          some (changeGoal (distinguishes closed r.1 ⟨_,q⟩ (same _ _ h)) r.2)
        else none : Option (Source q)).isSome = verify (write closed q) t
    unfold verify
    cases h : check closed t with
    | none => rfl
    | some r =>
      dsimp only
      split
      next h => exact h.symm
      next h => exact (Bool.eq_false_iff.mpr h).symm

theorem restores {q : Claim Closed Empty k} (d : Source q) :
    asProof q (pack (record closed d)) = some d := by
  unfold asProof
  rw [unpack_pack]
  dsimp only
  rw [roundtrip]
  dsimp only
  rw [dite_eq_left (self _)]
  rfl

def extract (p : Binary k) (w : List Bool) : Option (Code .num .num) :=
  match asProof (.all (.witness p)) w with
  | some d => some (solution d.toBook)
  | none => none

theorem accepts_exactly (p : Binary k) (w : List Bool) :
    (extract p w).isSome = test (write closed (.all (.witness p))) w := by
  rw [← gives_proof]
  unfold extract
  cases asProof _ _ <;> rfl

theorem obtains {p : Binary k} (d : Source (.all (.witness p))) :
    extract p (pack (record closed d)) = some (solution d.toBook) := by
  unfold extract
  rw [restores]

theorem works {p : Binary k} {w : List Bool} {c : Code .num .num}
    (h : extract p w = some c) (x : Count) {y : Data .num} (r : Run c (.num x) y) :
    Claim.trueAt noRoles (bind (bind absent x) (content y)) p := by
  unfold extract at h
  cases e : asProof (.all (.witness p)) w with
  | none =>
    rw [e] at h
    have g : (none : Option (Code .num .num)).isSome = true := congrArg Option.isSome h
    exact (Bool.false_ne_true g).elim
  | some d =>
    rw [e] at h
    have eq : solution d.toBook = c := Option.some.inj h
    exact solves_run d.toBook x (eq.symm ▸ r)

end ReasonProblem.Reading
