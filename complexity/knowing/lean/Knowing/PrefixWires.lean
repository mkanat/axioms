import Knowing.LayerGrid
import Knowing.PairedRestriction

/-! # Boolean values in the two copies of a prefix row -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X : Type} [DecidableEq X]

/-- A menu asks for a child extending one designated bit, or for a source clause. -/
inductive Kind
  | child (b : Bool)
  | leaf

abbrev Item (X : Type) := (X × Bool) ⊕ ℕ

inductive DataBit (X : Type)
  | bit (i : ℕ) (b : Bool)
  | pick (k : Kind) (S : Finset (Item X)) (flag : Bool)

abbrev Site (R : Layout X Bits) := ↥R.rows × Bool

inductive Wire (R : Layout X Bits)
  | control (j : ℕ)
  | active (u : Site R)
  | data (u : Site R) (key : DataBit X)

variable {R : Layout X Bits} {root : ↥R.rows}
    {menu : Finset ℕ} {enabled : ℕ → Bool} {F : ℕ → Clause ℕ}

/-- A source assignment violates at least one of the enabled clauses. -/
structure Rejection (menu : Finset ℕ) (enabled : ℕ → Bool) (F : ℕ → Clause ℕ) where
  pick : Bits → ℕ
  valid : ∀ a, pick a ∈ menu
  present : ∀ a, enabled (pick a) = true
  wrong : ∀ a, ¬ TrueAt a (F (pick a))

def Possible (menu : Finset ℕ) (enabled : ℕ → Bool) (F : ℕ → Clause ℕ) :=
  ∃ a : Bits, ∀ j ∈ menu, enabled j = true → TrueAt a (F j)

def rejection (h : ¬ Possible menu enabled F) : Rejection menu enabled F := by
  unfold Possible at h
  push Not at h
  exact ⟨fun a => (h a).choose,fun a => (h a).choose_spec.1,
    fun a => (h a).choose_spec.2.1,fun a => (h a).choose_spec.2.2⟩

def target (e : Rejection menu enabled F) (f : X → Setting) (s : Row X Bits) :
    Kind → Item X
  | .child b => .inl (s.next b,(f (s.next b)).1)
  | .leaf => .inr (e.pick s.label)

def answer (e : Rejection menu enabled F) (f : X → Setting) (s : Row X Bits) :
    DataBit X → Bool
  | .bit i b => decide (s.label i = b)
  | .pick k S _ => decide (target e f s k ∈ S)

def activeAt (root : ↥R.rows) (f : X → Setting) (u : Site R) :=
  decide (u.1.val = root.val ∨ (f u.1.val).1 = u.2)

def readWire (root : ↥R.rows) (e : Rejection menu enabled F)
    (f : X → Setting) (s : X → Row X Bits) : Wire R → Bool
  | .control j => enabled j
  | .active u => activeAt root f u
  | .data u key => if activeAt root f u then answer e f (s u.1.val) key else (f u.1.val).2

def home (root : ↥R.rows) : Wire R → X
  | .control _ => root.val
  | .active u => u.1.val
  | .data u _ => u.1.val

/-- The value on an active row can see the global settings, but reads the
state of only one row. Both signs of every non-root literal can be made true. -/
def wireTest (root : ↥R.rows) (e : Rejection menu enabled F) : Test R (Wire R) where
  owner := home root
  root := root.val
  inside v := by
    cases v with
    | control _ => exact root.property
    | active u | data u _ => exact u.1.property
  value := readWire root e
  reads f s t v h := by
    cases v with
    | control | active => rfl
    | data u key =>
      change t u.1.val = s u.1.val at h
      simp only [readWire,h]
  hit v ne b := by
    cases v with
    | control => exact (ne rfl).elim
    | active u =>
      change u.1.val ≠ root.val at ne
      refine ⟨(if b then u.2 else !u.2,false),?_⟩
      intro f s eq
      change f u.1.val = _ at eq
      cases b <;> simp [readWire,activeAt,ne,eq]
    | data u _ =>
      change u.1.val ≠ root.val at ne
      refine ⟨(!u.2,b),?_⟩
      intro f s eq
      change f u.1.val = _ at eq
      simp [readWire,activeAt,ne,eq]

def whole (menu : Finset ℕ) (u : Site R) : Kind → Finset (Item X)
  | .child _ => ((R.g u.1.val) ×ˢ (univ : Finset Bool)).image Sum.inl
  | .leaf => menu.image Sum.inr

theorem target_in (e : Rejection menu enabled F) (f : X → Setting)
    {s : X → Row X Bits} {u : Site R} (legal : Legal R.g R.go {u.1.val} s)
    (k : Kind) : target e f (s u.1.val) k ∈ whole menu u k := by
  cases k with
  | child b =>
    exact mem_image.mpr ⟨_,mem_product.mpr
      ⟨(legal _ (mem_singleton_self _) b).1,mem_univ _⟩,rfl⟩
  | leaf => exact mem_image.mpr ⟨_,e.valid _,rfl⟩

end Knowing.PrefixProof
