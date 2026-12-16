import Knowing.Decomposable

/-!
# Restricting a shared circuit

A gate is counted once per distinct internal expression. Replacing each
leaf with a constant or an input cannot increase this count. No bound
on copies made during evaluation enters the argument.
-/

namespace Knowing.Split
open Matching Finset

variable {V U : Type}

def Form.positive : Form V → Prop
  | .neg _ _ => False
  | .both a b | .either a b => a.positive ∧ b.positive
  | _ => True

def Form.nodes [DecidableEq V] : Form V → Finset (Form V)
  | .both a b => insert (.both a b) (a.nodes ∪ b.nodes)
  | .either a b => insert (.either a b) (a.nodes ∪ b.nodes)
  | _ => ∅

theorem Form.mono {a : Form V} (h : a.positive) {g h' : Graph V}
    (inc : ∀ i j, g i j → h' i j) (ok : a.holds false g) : a.holds false h' := by
  induction a with
  | const => exact ok
  | neg => exact h.elim
  | pos => exact inc _ _ ok
  | both a b l r => exact ⟨l h.1 ok.1,r h.2 ok.2⟩
  | either a b l r => exact Or.imp (l h.1) (r h.2) ok

/-- An input wire or a constant of a monotone circuit. -/
inductive Port (U : Type) where
  | value (b : Bool)
  | input (i j : U)

def Port.read : Port U → Form U
  | .value b => .const b
  | .input i j => .pos i j

def Form.sub (p q : V → V → Port U) : Form V → Form U
  | .const b => .const b
  | .pos i j => (p i j).read
  | .neg i j => (q i j).read
  | .both a b => .both (sub p q a) (sub p q b)
  | .either a b => .either (sub p q a) (sub p q b)

variable (p q : V → V → Port U)

theorem Form.sub_positive (a : Form V) : (a.sub p q).positive := by
  induction a with
  | const => trivial
  | pos i j => simp only [sub]; cases p i j <;> trivial
  | neg i j => simp only [sub]; cases q i j <;> trivial
  | both _ _ l r | either _ _ l r => exact ⟨l,r⟩

theorem Form.sub_size [DecidableEq V] [DecidableEq U] (a : Form V) :
    (a.sub p q).nodes.card ≤ a.nodes.card := by
  suffices h : (a.sub p q).nodes = a.nodes.image (Form.sub p q) by
    rw [h]
    exact card_image_le
  induction a with
  | const => simp [sub,nodes]
  | pos i j => simp only [sub]; cases p i j <;> simp [Port.read,nodes]
  | neg i j => simp only [sub]; cases q i j <;> simp [Port.read,nodes]
  | both _ _ l r | either _ _ l r => simp [nodes,sub,l,r,image_union]

theorem Form.sub_sound (a : Form V) {g : Graph U} {h : Graph V}
    (hp : ∀ i j, (p i j).read.holds false g → h i j)
    (hq : ∀ i j, (q i j).read.holds false g → ¬h i j)
    (ok : (a.sub p q).holds false g) : a.holds false h := by
  induction a with
  | const => exact ok
  | pos => exact hp _ _ ok
  | neg => exact Or.inr (hq _ _ ok)
  | both _ _ l r => exact ⟨l ok.1,r ok.2⟩
  | either _ _ l r => exact Or.imp l r ok

theorem Trace.sub_accept [DecidableEq V] {a : Form V} {σ : Equiv.Perm V} {D S : Finset V}
    {Z : Finset (V × V)} (tr : Trace false σ D Z a S) {g : Graph U}
    (hp : ∀ i, (p i (σ i)).read.holds false g)
    (hq : ∀ e ∈ Z, (q e.1 e.2).read.holds false g) :
    (a.sub p q).holds false g := by
  induction tr with
  | const => rfl
  | pos => exact hp _
  | neg i j ok => exact hq (i,j) (ok.resolve_left (by decide))
  | both _ _ _ l r => exact ⟨l,r⟩
  | left _ l => exact Or.inl l
  | right _ r => exact Or.inr r

def Certified (a : Form V) := ∀ g, a.holds false g → perfect g

end Knowing.Split
