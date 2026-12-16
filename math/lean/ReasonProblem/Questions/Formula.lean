import ReasonProblem.Questions.Writing

/-! A second sort of role. Its values are finite writings. The
language can ask the written question at a numeral. No clause
can inspect the spelling of a predicate argument. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Form : Type → Type → Type 1 where
  | empty : Form V W
  | eq (a b : Expr V) : Form V W
  | test (j : W) (a : Expr V) : Form V W
  | both (a b : Form V W) : Form V W
  | either (a b : Form V W) : Form V W
  | give (a b : Form V W) : Form V W
  | all (a : Form (Option V) W) : Form V W
  | witness (a : Form (Option V) W) : Form V W
  | every (a : Form V (Option W)) : Form V W
  | someQ (a : Form V (Option W)) : Form V W

variable {V W : Type}

def Form.deny (a : Form V W) := a.give .empty
def Form.equiv (a b : Form V W) := (a.give b).both (b.give a)
def Form.yes : Form V W := .eq .base .base

namespace Mode
variable (m : Mode)

theorem stableRead {t : Kind} (q : Claim Closed V t) (r : V → Count) :
    m.wrap (m.interprets q r) → m.interprets q r := by
  cases m
  · exact id
  exact Book.sound (ClassicalProof.stable .empty q) noRoles r

theorem stableAsk (w : Writing) (i : Count) :
    m.wrap (m.asks w i) → m.asks w i :=
  m.stableRead _ _

class View (m : Mode) (D : Type) where
  ask : D → Count → Prop
  closed : ∀ w i, m.wrap (ask w i) → ask w i

abbrev atWord {D : Type} [View m D] (w : D) (i : Count) := View.ask (m := m) w i
instance basic : View m Writing := ⟨m.asks,m.stableAsk⟩

variable {D : Type} [View m D]
theorem safe (w : D) (i : Count) :
    m.wrap (m.atWord w i) → m.atWord w i := View.closed _ _

def holds : {V W : Type} → Form V W → (V → Count) → (W → D) → Prop
  | _,_,.empty,_,_ => m.wrap False
  | _,_,.eq x y,r,_ => m.wrap (x.read r = y.read r)
  | _,_,.test i x,r,d => m.atWord (d i) (x.read r)
  | _,_,.both a b,r,d => m.wrap (holds a r d ∧ holds b r d)
  | _,_,.either a b,r,d => m.wrap (holds a r d ∨ holds b r d)
  | _,_,.give a b,r,d => holds a r d → holds b r d
  | _,_,.all a,r,d => ∀ x, holds a (bind r x) d
  | _,_,.witness a,r,d => m.wrap (∃ x, holds a (bind r x) d)
  | _,_,.every a,r,d => ∀ w, holds a r (bind d w)
  | _,_,.someQ a,r,d => m.wrap (∃ w, holds a r (bind d w))

theorem stable (a : Form V W) (r : V → Count) (d : W → D) :
    m.wrap (m.holds a r d) → m.holds a r d := by
  induction a with
  | empty | eq | both | either | witness | someQ => exact m.double.mp
  | test => exact m.safe _ _
  | give _ _ _ k => exact fun g h => k r d (m.map (fun f => f h) g)
  | all _ h => exact fun g x => h _ d (m.map (fun f => f x) g)
  | every _ h => exact fun g w => h r _ (m.map (fun f => f w) g)

variable (r : V → Count) (d : W → D)

theorem denial (a : Form V W) : m.holds a.deny r d ↔ ¬m.holds a r d :=
  ⟨fun g h => m.refuted (g h),fun g h => (g h).elim⟩

theorem pair (a b : Form V W) :
    m.holds (.both a b) r d ↔ m.holds a r d ∧ m.holds b r d :=
  ⟨fun e => ⟨m.stable a r d (m.map And.left e),m.stable b r d (m.map And.right e)⟩,
    m.includeProof⟩

theorem equivalence (a b : Form V W) :
    m.holds (a.equiv b) r d ↔ (m.holds a r d ↔ m.holds b r d) :=
  (m.pair _ _ _ _).trans ⟨fun g => ⟨g.1,g.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩

theorem eq (x y : Expr V) :
    m.holds (.eq x y) r d ↔ x.read r = y.read r := by
  refine ⟨?_,m.includeProof⟩
  intro g
  cases h : Quantity.agrees (x.read r) (y.read r)
  · exact (m.refuted (m.map (fun e => Bool.false_ne_true
      (h.symm.trans ((Quantity.agrees_iff _ _).mpr e))) g)).elim
  exact (Quantity.agrees_iff _ _).mp h

def Same (a b : D) := ∀ i, m.atWord a i ↔ m.atWord b i
theorem self (w : D) : m.Same w w := fun _ => Iff.rfl

end Mode
end ReasonProblem.Questions
