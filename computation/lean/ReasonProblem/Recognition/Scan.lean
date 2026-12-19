import ReasonProblem.Recognition.Branches

/-! A single state keeps the input numeral, current row and
position. A failed row is discarded. A disabled row makes a
permitted query, ignoring its result, in the comparison semantics. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
open Classical

variable {J : Type} [Fintype J]
def again (u : Row) : Cell := ((u.1,u.2+1),0)
def next (c : Cell) : Cell := (c.1,c.2+1)
def begin (n : ℕ) : Cell := ((n,0),0)

variable (p : Book J) (out : Row → Bool)

def success (x : Cell) := p.enabled x.1 ∧ ¬x.2 < p.width x.1

def advance (x : Cell) (a : Prop × Prop) : Cell :=
  if p.enabled x.1 ∧ p.keep x (reply a) then next x else again x.1

def scan : Rule J Cell := fun x =>
  if success p x then .inl (out x.1) else .inr (p.query x,advance p x)

theorem begin_ok : Computable begin :=
  (Computable.id.pair (Computable.const 0)).pair (Computable.const 0)

theorem again_ok : Computable again :=
  (Computable.fst.pair (Primrec.succ.to_comp.comp Computable.snd)).pair (Computable.const 0)

theorem next_ok : Computable next := Computable.fst.pair (Primrec.succ.to_comp.comp Computable.snd)

variable {p out}
theorem Written.success_ok (w : Written p) : ComputablePred (success p) :=
  both (pull w.enabled Computable.fst)
    (relation Primrec.nat_lt Computable.snd (w.width.comp Computable.fst)).not

theorem Written.advance_ok (w : Written p) (a : Prop × Prop) : Computable (advance p · a) := by
  have k : ComputablePred (fun c : Cell => p.keep c (reply a)) :=
    pull w.keep (Computable.id.pair (Computable.const (reply a)))
  have e : ComputablePred (fun c : Cell => p.enabled c.1) := pull w.enabled Computable.fst
  apply (choose (both e k) next_ok (again_ok.comp Computable.fst)).of_eq
  intro c
  by_cases t : p.enabled c.1 ∧ p.keep c (reply a) <;> simp [advance,t]

theorem Written.update (w : Written p) (a b : Prop) :
    Computable (follow (scan p out) a b) := by
  apply (choose w.success_ok Computable.id (w.advance_ok (a,b))).of_eq
  intro x
  by_cases e : success p x <;> simp [follow,scan,e]

theorem Written.field (w : Written p) {v : Question J → W J}
    (k : Computed (fun x => v (p.query x))) : Computed (fieldOf (scan p out) v) := by
  apply fields_equal (on_fields w.success_ok zeroes k)
  intro x
  by_cases e : success p x <;> simp [fieldOf,scan,e]

theorem Written.program (w : Written p) (a : Computable out) : Program (scan p out) := by
  refine ⟨fun b => ?_,w.field w.query.1,w.field w.query.2.1,w.field w.query.2.2,
    w.update _ _,w.update _ _,w.update _ _⟩
  apply (both w.success_ok (relation Primrec.eq (a.comp Computable.fst)
    (Computable.const b))).of_eq
  intro x
  by_cases e : success p x <;> simp [scan,e]

end
end ReasonProblem.Recognition
