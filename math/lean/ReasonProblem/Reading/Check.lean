import ReasonProblem.Reading.Steps
import ReasonProblem.Logic.Extraction

/-! Mechanical checking of a supplied closed arithmetic proof.
Every acceptance contains the derivation, every derivation can be checked. -/
namespace ReasonProblem.Reading
open ReasonSpace Term Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def matchTree : Tree → Tree → Bool
  | .point false,.point false | .point true,.point true => true
  | .joint l r,.joint a b => matchTree l a && matchTree r b
  | .point true,.point false | .point false,.point true
  | .point _,.joint _ _ | .joint _ _,.point _ => false

theorem self (t : Tree) : matchTree t t = true := by
  induction t with
  | point i => cases i <;> rfl
  | joint l r x y => rw [matchTree,x,y]; rfl

private theorem fail : false = true → False := by
  let P : Bool → Prop := fun b => Bool.rec False True b
  exact fun e => (congrArg P e).mpr trivial

private theorem both {x y : Bool} (h : (x && y) = true) : x = true ∧ y = true := by
  cases x with
  | false => exact (fail h).elim
  | true => exact ⟨rfl,h⟩

theorem same (t u : Tree) (h : matchTree t u = true) : t = u := by
  induction t generalizing u with
  | point i =>
    cases u with
    | point j => cases i <;> cases j <;> first | rfl | exact (fail h).elim
    | joint => cases i <;> exact (fail h).elim
  | joint l r a b =>
    cases u with
    | point => exact (fail h).elim
    | joint x y =>
      have e := both h
      exact congrArg₂ joint (a _ e.1) (b _ e.2)

variable {V : Type} {s t : Kind} {p : Claim Closed V s}

def changeGoal {a b : Formula V} (h : a = b) (d : Source a.2) : Source b.2 :=
  h ▸ d

def detach (σ : Scope V) (f x : Checked V) : Option (Checked V) :=
  match f with
  | ⟨⟨_,.give a b⟩,d⟩ =>
    if h : matchTree (write σ x.1.2) (write σ a) = true then
      let e := distinguishes σ x.1 ⟨_,a⟩ (same _ _ h)
      some ⟨⟨_,b⟩,.use d (changeGoal e x.2)⟩
    else none
  | _ => none

theorem detach_ok (σ : Scope V) {q : Claim Closed V t}
    (d : Source (.give p q)) (e : Source p) :
    detach σ ⟨⟨_,_⟩,d⟩ ⟨⟨_,_⟩,e⟩ = some ⟨⟨_,_⟩,.use d e⟩ := by
  change (if h : matchTree (write σ p) (write σ p) = true then
      some ⟨⟨_,q⟩,Source.use d
        (changeGoal (distinguishes σ ⟨_,p⟩ ⟨_,p⟩ (same _ _ h)) e)⟩
    else none : Option (Checked V)) = _
  rw [dite_eq_left (self _)]
  rfl

def record : {V : Type} → Scope V → {s : Kind} → {p : Claim Closed V s} → Source p → Tree
  | _,σ,_,_,.start i => joint (point false) (inscribe σ i)
  | _,σ,_,_,.use d e => joint (joint (point false) (record σ d)) (record σ e)
  | _,σ,_,_,.close d => joint (point true) (record σ.more d)

def check : {V : Type} → Scope V → Tree → Option (Checked V)
  | _,σ,.joint (.point false) i => checkInitial σ i
  | _,σ,.joint (.joint (.point false) d) e => do detach σ (← check σ d) (← check σ e)
  | _,σ,.joint (.point true) d => do
    let ⟨⟨_,_⟩,u⟩ ← check σ.more d
    return ⟨⟨_,_⟩,.close u⟩
  | _,_,.point _ | _,_,.joint (.joint (.point true) _) _
  | _,_,.joint (.joint (.joint _ _) _) _ => none

theorem roundtrip (σ : Scope V) (d : Source p) :
    check σ (record σ d) = some ⟨⟨_,p⟩,d⟩ := by
  induction d with
  | start i => exact check_initial σ i
  | use d e u v => rw [record,check,u,v]; exact detach_ok σ d e
  | close _ u => rw [record,check,u]; rfl

end ReasonProblem.Reading

namespace ReasonProblem.Reading
open ReasonSpace Term Written Script
variable {k : Kind}

/-- This interface takes two arbitrary inscriptions, the requested
conclusion and the proposed proof. -/
def verify (goal proof : Tree) : Bool :=
  match check closed proof with
  | none => false
  | some u => matchTree (write closed u.1.2) goal

theorem exact_range (p : Claim Closed Empty k) :
    (∃ t, verify (write closed p) t = true) ↔ Nonempty (TheoremOf p) := by
  constructor
  · rintro ⟨t,h⟩
    unfold verify at h
    cases e : check closed t with
    | none => rw [e] at h; exact (fail h).elim
    | some u =>
      rw [e] at h
      have eq := distinguishes closed u.1 ⟨_,p⟩ (same _ _ h)
      exact ⟨(changeGoal eq u.2).toBook⟩
  rintro ⟨d⟩
  refine ⟨record closed d.discharge,?_⟩
  unfold verify
  rw [roundtrip]
  exact self _

theorem sound (p : Claim Closed Empty k) (t : Tree) (h : verify (write closed p) t = true) :
    Claim.trueAt noRoles absent p := by
  obtain ⟨d⟩ := (exact_range p).mp ⟨t,h⟩
  exact proven d

theorem no_contradiction (t : Tree) : verify (write closed .empty) t ≠ true :=
  fun h => sound .empty t h

private def statement : Claim Closed Empty .unit := .eq .base .base
private def one : Claim Closed Empty .unit := .eq (.step .base) (.step .base)
private def premise : Source statement := .start (.refl .base)
private def conditional : Source (.give statement (.give one statement)) := .start .retain

/-- Changing a premise, reporting a different conclusion, leaving a
variable unbound, and using a bare mark as a proof all fail. -/
theorem tests :
    check closed (joint (joint (point false) (record closed conditional))
        (record closed (.start (.refl (.step .base))))) = none ∧
    verify (write closed one) (record closed premise) = false ∧
    readExpr closed (writeExpr closed.more (.var none)) = none ∧
    check closed (point true) = none ∧
    verify (write closed (.give one statement))
      (record closed (.use conditional premise)) = true := by
  exact ⟨rfl,rfl,rfl,rfl,rfl⟩

end ReasonProblem.Reading
