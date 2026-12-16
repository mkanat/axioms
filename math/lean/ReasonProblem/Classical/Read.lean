import ReasonProblem.Classical.Equivalence
import ReasonProblem.Reading.Extract

/-! Read a classical proof directly. The additional case contains
one formula whose scope is checked before the schema is used. -/
namespace ReasonProblem.Written.ClassicalProof.Parse
open ReasonSpace Term Script Reading
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V : Type} {s t : Kind} {p : Claim Closed V s}

abbrev Accepted (V : Type) := (a : Reading.Formula V) × PA a.2

def changeGoal {a b : Reading.Formula V} (h : a = b) (d : PA a.2) : PA b.2 :=
  h ▸ d

def detach (σ : Scope V) (f x : Accepted V) : Option (Accepted V) :=
  match f with
  | ⟨⟨_,.give a b⟩,d⟩ =>
    if h : matchTree (write σ x.1.2) (write σ a) = true then
      let e := distinguishes σ x.1 ⟨_,a⟩ (Reading.same _ _ h)
      some ⟨⟨_,b⟩,.apply d (changeGoal e x.2)⟩
    else none
  | _ => none

theorem detach_ok (σ : Scope V) {q : Claim Closed V t}
    (d : PA (.give p q)) (e : PA p) :
    detach σ ⟨⟨_,_⟩,d⟩ ⟨⟨_,_⟩,e⟩ = some ⟨⟨_,_⟩,.apply d e⟩ := by
  change (if h : matchTree (write σ p) (write σ p) = true then
      some ⟨⟨_,q⟩,PA.apply d
        (changeGoal (distinguishes σ ⟨_,p⟩ ⟨_,p⟩ (Reading.same _ _ h)) e)⟩
    else none : Option (Accepted V)) = _
  rw [dite_eq_left (self _)]
  rfl

def book : {V : Type} → Scope V → {s : Kind} → {p : Claim Closed V s} → PA p → Tree
  | _,σ,_,_,.initial i => joint (point false) (inscribe σ i)
  | _,σ,_,_,.remove a => joint (joint (point true) (write σ a)) (point false)
  | _,σ,_,_,.apply d e => joint (joint (point false) (book σ d)) (book σ e)
  | _,σ,_,_,.close d => joint (point true) (book σ.more d)

def inspect : {V : Type} → Scope V → Tree → Option (Accepted V)
  | _,σ,.joint (.point false) i => do
    let ⟨⟨_,_⟩,p⟩ ← checkInitial σ i
    return ⟨⟨_,_⟩,PA.ofDirect p⟩
  | _,σ,.joint (.joint (.point true) a) (.point false) => do
    let p := (← read σ a).2
    return ⟨⟨_,_⟩,.remove p⟩
  | _,σ,.joint (.joint (.point false) d) e => do detach σ (← inspect σ d) (← inspect σ e)
  | _,σ,.joint (.point true) d => do
    let ⟨⟨_,_⟩,u⟩ ← inspect σ.more d
    return ⟨⟨_,_⟩,.close u⟩
  | _,_,.point _ | _,_,.joint (.joint (.joint _ _) _) _
  | _,_,.joint (.joint (.point true) _) (.point true)
  | _,_,.joint (.joint (.point true) _) (.joint _ _) => none

theorem roundtrip (σ : Scope V) (d : PA p) :
    inspect σ (book σ d) = some ⟨⟨_,p⟩,d⟩ := by
  induction d with
  | initial i => rw [book,inspect,check_initial]; rfl
  | remove a => rw [book,inspect,read_ok]; rfl
  | apply d e u v => rw [book,inspect,u,v]; exact detach_ok σ d e
  | close _ u => rw [book,inspect,u]; rfl

def proof (q : Claim Closed Empty t) (w : List Bool) : Option (PA q) :=
  match unpack w with
  | none => none
  | some t =>
    match inspect closed t with
    | none => none
    | some r =>
      if e : matchTree (write closed r.1.2) (write closed q) = true then
        some (changeGoal (distinguishes closed r.1 ⟨_,q⟩ (Reading.same _ _ e)) r.2)
      else none

variable {q : Claim Closed Empty t}

theorem restored (d : PA q) : proof q (pack (book closed d)) = some d := by
  unfold proof
  rw [unpack_pack]
  dsimp only
  rw [roundtrip]
  dsimp only
  rw [dite_eq_left (self _)]
  rfl

theorem accepts (q : Claim Closed Empty t) :
    (∃ w, (proof q w).isSome = true) ↔ Nonempty (PA q) := by
  constructor
  · rintro ⟨w,h⟩
    cases e : proof q w with
    | none => rw [e] at h; exact (Bool.false_ne_true h).elim
    | some d => exact ⟨d⟩
  rintro ⟨d⟩
  exact ⟨_,by rw [restored d]; rfl⟩

end ReasonProblem.Written.ClassicalProof.Parse
