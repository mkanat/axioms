import ReasonProblem.Questions.Steps

/-! The proof and its proposed conclusion are two arbitrary inscriptions.
A successful check supplies a proof in the chosen calculus. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Ink
open Reading ReasonSpace Term

variable {m : Mode} {V W : Type} {a b : Form V W}

def detach (s : Scope V) (t : Scope W) (f x : Received m V W) : Option (Received m V W) :=
  match f with
  | ⟨.give a b,d⟩ =>
    if h : matchTree (put s t x.1) (put s t a) = true then
      let e := faithful s t (same _ _ h)
      some ⟨b,.use d (e ▸ x.2)⟩
    else none
  | _ => none

theorem detach_ok (s : Scope V) (t : Scope W)
    (d : Argument m (.give a b)) (e : Argument m a) :
    detach s t ⟨_,d⟩ ⟨_,e⟩ = some ⟨_,.use d e⟩ := by
  change (if h : matchTree (put s t a) (put s t a) = true then
      some ⟨b,Argument.use d (faithful s t (same _ _ h) ▸ e)⟩
    else none : Option (Received m V W)) = _
  rw [dite_eq_left (Reading.self _)]

def record : {V W : Type} → Scope V → Scope W → {a : Form V W} → Argument m a → Tree
  | _,_,s,t,_,.start i => joint (point false) (inscribe s t i)
  | _,_,s,t,_,.use d e => joint (joint (point false) (record s t d)) (record s t e)
  | _,_,s,t,_,.close d => joint (point true) (record s.more t d)
  | _,_,s,t,_,.bindQuestion d => joint (joint (point true) (point false)) (record s t.more d)

def check (m : Mode) : {V W : Type} → Scope V → Scope W → Tree → Option (Received m V W)
  | _,_,s,t,.joint (.point false) i => firstLine m s t i
  | _,_,s,t,.joint (.joint (.point false) d) e => do
    detach s t (← check m s t d) (← check m s t e)
  | _,_,s,t,.joint (.point true) d => do
    let ⟨_,u⟩ ← check m s.more t d
    return ⟨_,.close u⟩
  | _,_,s,t,.joint (.joint (.point true) (.point false)) d => do
    let ⟨_,u⟩ ← check m s t.more d
    return ⟨_,.bindQuestion u⟩
  | _,_,_,_,.point _
  | _,_,_,_,.joint (.joint (.point true) (.point true)) _
  | _,_,_,_,.joint (.joint (.point true) (.joint _ _)) _
  | _,_,_,_,.joint (.joint (.joint _ _) _) _ => none

theorem roundtrip (s : Scope V) (t : Scope W) (d : Argument m a) :
    check m s t (record s t d) = some ⟨a,d⟩ := by
  induction d with
  | start i => exact inscribe_ok s t i
  | use d e u v => rw [record,check,u,v]; exact detach_ok s t d e
  | close _ u | bindQuestion _ u => rw [record,check,u]; rfl

def verify (m : Mode) (goal proof : Tree) :=
  match check m closed closed proof with
  | none => false
  | some u => matchTree (put closed closed u.1) goal

def test (m : Mode) (goal proof : List Bool) :=
  match unpack goal, unpack proof with
  | some g, some p => verify m g p
  | _,_ => false

def statement (a : Form Empty Empty) := pack (put closed closed a)

variable {p : Form Empty Empty}

def certificate (d : Proof m .yes p) := pack (record closed closed d.discharge)

theorem accepts (d : Proof m .yes p) :
    test m (statement p) (certificate d) = true := by
  unfold test statement certificate
  rw [unpack_pack,unpack_pack]
  change verify _ _ _ = _
  unfold verify
  rw [roundtrip]
  exact Reading.self _

theorem recovered (x y : List Bool) (e : test m x y = true) :
    ∃ p : Form Empty Empty, unpack x = some (put closed closed p) ∧ Nonempty (Proof m .yes p) := by
  unfold test at e
  cases g : unpack x with
  | none => rw [g] at e; exact (Bool.false_ne_true e).elim
  | some v =>
    cases h : unpack y with
    | none => rw [g,h] at e; exact (Bool.false_ne_true e).elim
    | some w =>
      rw [g,h] at e
      change verify m v w = true at e
      unfold verify at e
      cases u : check m closed closed w with
      | none => rw [u] at e; exact (Bool.false_ne_true e).elim
      | some d =>
        rw [u] at e
        exact ⟨_,congrArg some (same _ _ e).symm,⟨d.2.proof⟩⟩

theorem exact_range (m : Mode) (p : Form Empty Empty) :
    (∃ w, test m (statement p) w = true) ↔ Nonempty (Proof m .yes p) := by
  constructor
  · rintro ⟨w,h⟩
    obtain ⟨q,e,d⟩ := recovered _ _ h
    rw [statement,unpack_pack] at e
    exact faithful closed closed (Option.some.inj e) ▸ d
  exact fun ⟨d⟩ => ⟨_,accepts d⟩

theorem no_contradiction (m : Mode) (w : List Bool) : test m (statement .empty) w ≠ true :=
  fun h => Proof.consistent m ((exact_range _ _).mp ⟨w,h⟩)

end Ink
end ReasonProblem.Questions
