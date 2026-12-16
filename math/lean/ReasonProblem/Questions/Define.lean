import ReasonProblem.Questions.Arithmetic

/-! Formulas with predicate parameters, and rules for composing
them. Every abbreviation carries its expansion into finite syntax.
The interpretation theorem covers both readings of the same text. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Quantity CollectionOrderSyntax Describe
variable {V W : Type}

abbrev Meaning (V W : Type) := Mode → Env V → (W → Count → Prop) → Prop

structure Defines (P : Meaning V W) : Type 1 where
  text : Form V W
  numerical : text.numerical
  correct : ∀ m {D : Type} [Mode.View m D] (r : Env V) (d : W → D),
    m.holds text r d ↔ P m r (fun j => m.atWord (d j))

namespace Defines
variable {P Q : Meaning V W}

def change (a : Defines P) (e : ∀ m {D : Type} [Mode.View m D] (r : Env V) (d : W → D),
    P m r (fun j => m.atWord (d j)) ↔ Q m r (fun j => m.atWord (d j))) : Defines Q :=
  ⟨a.text,a.numerical,fun m _ _ r d => (a.correct m r d).trans (e m r d)⟩

theorem stable (a : Defines P) (m : Mode) {D : Type} [Mode.View m D] (r : Env V) (d : W → D) :
    let q := P m r (fun j => m.atWord (d j))
    m.wrap q → q :=
  fun u => (a.correct m r d).mp (m.stable _ _ _ (m.map (a.correct m r d).mpr u))

def yes : Defines (fun _ _ _ => True : Meaning V W) :=
  ⟨.yes,trivial,fun m _ _ _ _ => ⟨fun _ => trivial,fun _ => m.includeProof rfl⟩⟩
def no : Defines (fun _ _ _ => False : Meaning V W) :=
  ⟨.empty,trivial,fun m _ _ _ _ => ⟨m.refuted,False.elim⟩⟩

def both (a : Defines P) (b : Defines Q) : Defines (fun m r d => P m r d ∧ Q m r d) :=
  ⟨.both a.text b.text,⟨a.numerical,b.numerical⟩,
    fun m _ _ r d => (m.pair r d _ _).trans (and_congr (a.correct m r d) (b.correct m r d))⟩

def either (a : Defines P) (b : Defines Q) :
    Defines (fun m r d => m.wrap (P m r d ∨ Q m r d)) :=
  ⟨.either a.text b.text,⟨a.numerical,b.numerical⟩,
    fun m _ _ r d => m.congr (or_congr (a.correct m r d) (b.correct m r d))⟩

def give (a : Defines P) (b : Defines Q) : Defines (fun m r d => P m r d → Q m r d) :=
  ⟨.give a.text b.text,⟨a.numerical,b.numerical⟩,
    fun m _ _ r d => imp_congr (a.correct m r d) (b.correct m r d)⟩

def deny (a : Defines P) : Defines (fun m r d => ¬P m r d) := a.give no

def iff (a : Defines P) (b : Defines Q) : Defines (fun m r d => P m r d ↔ Q m r d) :=
  ((a.give b).both (b.give a)).change fun _ _ _ _ _ =>
    ⟨fun h => ⟨h.1,h.2⟩,fun e => ⟨e.mp,e.mpr⟩⟩

variable {R : Mode → Env V → (W → Count → Prop) → Count → Prop}

def all (a : Defines (fun m r d => R m (outer r) d (here r))) :
    Defines (fun m r d => ∀ x, R m r d x) :=
  ⟨.all a.text,a.numerical,fun m _ _ r d => forall_congr' fun i => a.correct m (bind r i) d⟩

def witness (a : Defines (fun m r d => R m (outer r) d (here r))) :
    Defines (fun m r d => m.wrap (∃ x, R m r d x)) :=
  ⟨.witness a.text,a.numerical,
    fun m _ _ r d => m.congr (exists_congr fun i => a.correct m (bind r i) d)⟩

variable {S : Env V → Prop} {f g : Env V → Count}

def decided (a : States S) (e : ∀ r, S r ∨ ¬S r) :
    Defines (fun _ r _ => S r : Meaning V W) :=
  ⟨includeClaim W a.text,standard _ _,fun m _ _ r d => by
    apply (m.included _ _ d).trans
    cases m
    · exact a.exactAt r
    apply (a.negativeAt r).trans
    exact ⟨fun h => (e r).resolve_right h,Double.refute⟩⟩

def same (a : Names f) (b : Names g) :
    Defines (fun _ r _ => f r = g r : Meaning V W) :=
  decided (a.same b) fun r => by
    cases h : agrees (f r) (g r)
    · exact .inr fun k => Bool.false_ne_true (h.symm.trans ((agrees_iff _ _).mpr k))
    exact .inl ((agrees_iff _ _).mp h)

def lt (a : Names f) (b : Names g) :
    Defines (fun _ r _ => f r <ₙ g r : Meaning V W) :=
  decided (a.lt b) fun _ => (split_order _ _).imp_right Le.not_lt

def test (j : W) (a : Names f) : Defines (fun _ r d => d j (f r)) := by
  let u : Defines (fun _ r d => d j (here r) : Meaning (Option V) W) :=
    ⟨.test j (.var none),trivial,fun _ _ _ _ _ => Iff.rfl⟩
  apply (witness (R := fun _ r d x => f r = x ∧ d j x)
    ((same a.up Names.last).both u)).change
  intro m D v r d
  exact ⟨fun h => m.safe _ _ (m.map (fun ⟨_,e,k⟩ => e.symm ▸ k) h),
    fun h => m.includeProof ⟨_,rfl,h⟩⟩

def choose (a : Names f) (b : Names g) (u : Defines P) (v : Defines Q) :
    Defines (fun m r d => if agrees (f r) (g r) then P m r d else Q m r d) := by
  let eq := same (W := W) a b
  apply ((eq.give u).both (eq.deny.give v)).change
  intro m D v r d
  cases h : agrees (f r) (g r)
  · have e : f r ≠ g r := fun p => Bool.false_ne_true (h.symm.trans ((agrees_iff _ _).mpr p))
    exact ⟨fun t => t.2 e,fun t => ⟨fun p => (e p).elim,fun _ => t⟩⟩
  have e := (agrees_iff _ _).mp h
  exact ⟨fun t => t.1 e,fun t => ⟨fun _ => t,fun p => (p e).elim⟩⟩

end Defines
end ReasonProblem.Questions
