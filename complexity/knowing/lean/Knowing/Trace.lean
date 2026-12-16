import Knowing.Tradeoff

/-!
# Shared AND gates and accepting traces

A negation normal form graph can be unfolded into an expression.
We charge one AND for each distinct pair of children anywhere in that
expression. A trace picks one true child at OR and both children at AND.
It records a set of positive rows, with global allowances D for rows
used more than once and Z for distinct absent edges. The flag relax
lets us later erase negative literals in a decomposable circuit.
-/

namespace Knowing.Split
open Matching Finset

inductive Form (V : Type) where
  | const (b : Bool)
  | pos (i j : V)
  | neg (i j : V)
  | both (a b : Form V)
  | either (a b : Form V)
  deriving DecidableEq

variable {V : Type}

def Form.holds (relax : Bool) (g : Graph V) : Form V → Prop
  | .const b => b = true
  | .pos i j => g i j
  | .neg i j => relax = true ∨ ¬ g i j
  | .both a b => a.holds relax g ∧ b.holds relax g
  | .either a b => a.holds relax g ∨ b.holds relax g

variable [DecidableEq V]

def Form.pairs : Form V → Finset (Form V × Form V)
  | .both a b => insert (a,b) (a.pairs ∪ b.pairs)
  | .either a b => a.pairs ∪ b.pairs
  | _ => ∅

inductive Trace (r : Bool) (σ : Equiv.Perm V) (D : Finset V) (Z : Finset (V × V)) :
    Form V → Finset V → Prop where
  | const : Trace r σ D Z (.const true) ∅
  | pos (i) : Trace r σ D Z (.pos i (σ i)) {i}
  | neg (i j) (ok : r = true ∨ (i,j) ∈ Z) : Trace r σ D Z (.neg i j) ∅
  | both {a b S T} (l : Trace r σ D Z a S) (h : Trace r σ D Z b T)
      (overlap : S ∩ T ⊆ D) : Trace r σ D Z (.both a b) (S ∪ T)
  | left {a b S} (l : Trace r σ D Z a S) : Trace r σ D Z (.either a b) S
  | right {a b T} (h : Trace r σ D Z b T) : Trace r σ D Z (.either a b) T

variable {r : Bool} {σ : Equiv.Perm V} {D S : Finset V} {Z : Finset (V × V)}
  {a : Form V}

def hasRows (σ : Equiv.Perm V) (S : Finset V) (g : Graph V) :=
  ∀ i ∈ S, g i (σ i)

def avoids (Z : Finset (V × V)) (g : Graph V) := ∀ e ∈ Z, ¬ g e.1 e.2

theorem Trace.force (h : Trace r σ D Z a S) (g : Graph V) (hp : hasRows σ S g)
    (hz : avoids Z g) : a.holds r g := by
  induction h with
  | const => rfl
  | pos i => exact hp i (mem_singleton_self _)
  | neg i j ok => exact ok.imp_right (fun he => hz _ he)
  | both l h _ ihl ihr =>
    exact ⟨ihl (fun i hi => hp _ (mem_union_left _ hi)),
      ihr (fun i hi => hp _ (mem_union_right _ hi))⟩
  | left _ ih => exact Or.inl (ih hp)
  | right _ ih => exact Or.inr (ih hp)

/-- A single triple per distinct AND. Its third predicate describes
all contexts in which the AND suffices for a matching. -/
def atGate (r : Bool) (pair : Form V × Form V) : Triple V :=
  fun t g =>
    if t = 0 then pair.1.holds r g
    else if t = 1 then pair.2.holds r g
    else pair.1.holds r g → pair.2.holds r g → perfect g

omit [DecidableEq V] in
theorem gate_sound (r : Bool) (pair : Form V × Form V) : Sound (atGate r pair) := by
  intro g h
  have h₀ := h 0
  have h₁ := h 1
  have h₂ := h 2
  simp [atGate] at h₀ h₁ h₂
  exact h₂ h₀ h₁

def Context (r : Bool) (σ : Equiv.Perm V) (K : Finset V) (Z : Finset (V × V)) (a : Form V) :=
  ∀ g, hasRows σ K g → avoids Z g → a.holds r g → perfect g

omit [DecidableEq V] in
theorem Context.empty {K : Finset V} (correct : ∀ g, a.holds r g → perfect g) :
    Context r σ K Z a := fun g _ _ => correct g

theorem Trace.covers [Fintype V] (h : Trace r σ D Z a S) {K : Finset V}
    (ctx : Context r σ K Z a) (legal : ∀ i, (i,σ i) ∉ Z) :
    S ∪ K = univ := by
  let g : Graph V := fun i j => i ∈ S ∪ K ∧ j = σ i
  have hz : avoids Z g := by
    rintro ⟨i,j⟩ hZ ⟨_,he⟩
    exact legal i ((show j = σ i from he) ▸ hZ)
  have ha := h.force g (fun i hi => ⟨mem_union_left _ hi,rfl⟩) hz
  obtain ⟨π,hπ⟩ := ctx g (fun i hi => ⟨mem_union_right _ hi,rfl⟩) hz ha
  exact eq_univ_of_forall (fun i => (hπ i).1)

end Knowing.Split
