import ReasonProblem.Proofs.Unique
import ReasonProblem.Proofs.Operations

/-! Three things a finite table may say about a number. Each entry
specifies the number of free places. Its interpretation must hold for
every way of naming those places. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ClassicalProof

inductive SortOf where
  | expression | formula | proved

def SortOf.mark : SortOf → Count
  | .expression => zero
  | .formula => next zero
  | .proved => next (next zero)

theorem SortOf.separate {i j : SortOf} (e : i.mark = j.mark) : i = j := by
  cases i <;> cases j <;> try rfl
  all_goals
    repeat apply cancel at e
    first | exact (no_zero _ e).elim | exact (no_zero _ e.symm).elim

def line (k : SortOf) (n w : Count) := Simulate.triple k.mark n w

def Holds (k : SortOf) (n w : Count) :=
  ∀ {V : Type} (a : Scope V), a.length = n →
    match k with
    | .expression => ∃ x, term a x = w
    | .formula => ∃ t, ∃ p : Claim Closed V t, claim a p = w
    | .proved => ∃ t, ∃ p : Claim Closed V t, claim a p = w ∧ Nonempty (PA p)

def Valid (u : Count) := ∃ k n w, u = line k n w ∧ Holds k n w

variable {k : SortOf} {n w : Count}
theorem post (e : Holds k n w) : Valid (line k n w) := ⟨k,n,w,rfl,e⟩

theorem read (e : Valid (line k n w)) : Holds k n w := by
  obtain ⟨l,m,x,t,h⟩ := e
  obtain ⟨g,rfl,rfl⟩ := Derivation.Typing.triple_eq t
  obtain rfl := SortOf.separate g
  exact h

variable {V : Type} (a : Scope V)

theorem expressionAt (e : Valid (line .expression a.length w)) :
    ∃ x, term a x = w := read e a rfl

theorem formulaAt (e : Valid (line .formula a.length w)) :
    ∃ t, ∃ p : Claim Closed V t, claim a p = w := read e a rfl

theorem theoremAt (e : Valid (line .proved a.length w)) :
    ∃ t, ∃ p : Claim Closed V t, claim a p = w ∧ Nonempty (PA p) := read e a rfl

theorem provenAt {t : Kind} (p : Claim Closed V t)
    (h : Valid (line .proved a.length (claim a p))) : Nonempty (PA p) := by
  obtain ⟨_,q,e,hq⟩ := theoremAt a h
  have change : ∀ f g : Reading.Formula V, f = g → Nonempty (PA f.2) → Nonempty (PA g.2) :=
    fun _ _ e h => e ▸ h
  exact change _ _ (unique a e) hq

end ReasonProblem.Numbering
