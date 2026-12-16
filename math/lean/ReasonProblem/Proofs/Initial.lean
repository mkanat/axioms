import ReasonProblem.Proofs.Syntax

/-! Every line written by a rule for a propositional or numerical
initial line is in fact derivable in the given arithmetic. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Derivation ClassicalProof
namespace Sound

abbrev E (n x : Count) := Valid (line .expression n x)
abbrev F (n x : Count) := Valid (line .formula n x)
abbrev P (n x : Count) := Valid (line .proved n x)
variable {n x y z : Count}

theorem initial {V : Type} (v : Scope V) {t : Kind} {p : Claim Closed V t} (i : Initial p) :
    ∃ k, ∃ q : Claim Closed V k, claim v q = claim v p ∧ Nonempty (PA q) :=
  ⟨_,p,rfl,⟨.initial i⟩⟩

theorem one (h : F n x) : P n (give start x) ∧ P n (give (deny (deny x)) x) := by
  refine ⟨post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,p,rfl⟩ := formulaAt v h
  · exact ⟨_,.give .empty p,rfl,⟨.initial .falsehood⟩⟩
  exact ⟨_,_,rfl,⟨.remove p⟩⟩

theorem two (h : F n x) (k : F n y) :
    P n (give x (give y x)) ∧ P n (give x (give y (both x y))) ∧
    P n (give (both x y) x) ∧ P n (give (both x y) y) ∧
    P n (give x (either x y)) ∧ P n (give y (either x y)) := by
  refine ⟨post ?_,post ?_,post ?_,post ?_,post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,p,rfl⟩ := formulaAt v h
    obtain ⟨_,q,rfl⟩ := formulaAt v k
  · exact initial v (p := .give p (.give q p)) .retain
  · exact initial v (p := .give p (.give q (.both p q))) .pair
  · exact initial v (p := .give (.both p q) p) .left
  · exact initial v (p := .give (.both p q) q) .right
  · exact initial v (p := .give p (.either p q)) .first
  exact initial v (p := .give q (.either p q)) .second

theorem three (h : F n x) (k : F n y) (l : F n z) :
    P n (give (give x (give y z)) (give (give x y) (give x z))) ∧
    P n (give (give x z) (give (give y z) (give (either x y) z))) := by
  refine ⟨post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,p,rfl⟩ := formulaAt v h
    obtain ⟨_,q,rfl⟩ := formulaAt v k
    obtain ⟨_,r,rfl⟩ := formulaAt v l
  · exact initial v (.distribute (a := p) (b := q) (c := r))
  exact initial v (.cases (a := p) (b := q) (c := r))

theorem logic (r : Typing.Row) : Table.logic.closed r Valid := by
  intro h
  obtain ⟨f,g⟩ := one (n := r.a) (x := r.b) h
  refine ⟨f,g,?_⟩
  intro k
  obtain ⟨a,b,c,d,e,i⟩ := two (n := r.a) (x := r.b) (y := r.c) h k
  exact ⟨a,b,c,d,e,i,three (z := r.d) h k⟩

theorem units (h : E n x) :
    P n (equal x x) ∧ P n (deny (equal (step x) start)) ∧
    P n (equal (sum start x) x) ∧ P n (equal (product start x) start) := by
  refine ⟨post ?_,post ?_,post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨p,rfl⟩ := expressionAt v h
  · exact initial v (.refl p)
  · exact initial v (.separate (x := p))
  · exact initial v (.equation (.addBase p))
  exact initial v (.equation (.mulBase p))

theorem calculations (h : E n x) (k : E n y) :
    P n (give (equal (step x) (step y)) (equal x y)) ∧
    P n (equal (sum (step x) y) (step (sum x y))) ∧
    P n (equal (product (step x) y) (sum y (product x y))) := by
  refine ⟨post ?_,post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨p,rfl⟩ := expressionAt v h
    obtain ⟨q,rfl⟩ := expressionAt v k
  · exact initial v (.injective (x := p) (y := q))
  · exact initial v (.equation (.addStep p q))
  exact initial v (.equation (.mulStep p q))

theorem arithmetic (r : Typing.Row) : Table.arithmetic.closed r Valid := by
  intro h
  obtain ⟨a,b,c,d⟩ := units (n := r.a) (x := r.b) h
  exact ⟨a,b,c,d,calculations (y := r.c) h⟩

end Sound
end ReasonProblem.Numbering
