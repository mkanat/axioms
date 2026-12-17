import Knowing.ProofBlock

/-! # Counterexamples at the final rows of the quantified construction -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

namespace Leaf

/-- Split the guarded triple, putting the sole external literal first. -/
def Pair (p a b c u : Bool) : Prop :=
  (p = true → a = true ∨ u = true) ∧ (u = true → b = true ∨ c = true)

def splitBit (p b c : Bool) : Bool := b || (p && c)

theorem simplify : ∀ p a b c : Bool,
    Pair p a b c (splitBit p b c) ↔ (p = true → a = true ∨ b = true ∨ c = true) := by
  unfold Pair splitBit
  decide

theorem necessary : ∀ p a b c u, Pair p a b c u →
    p = true → a = true ∨ b = true ∨ c = true := by
  unfold Pair
  decide

structure Fields where
  t : Bool
  u : Bool
  first : Bool
  second : Bool
  third : Bool

/-- p enables the row, r makes it live and q indicates an absent clause.
All three disjuncts of a source clause are evaluated locally. -/
def Test (p r q a b c : Bool) (v : Fields) :=
  Pair p q (!r) v.t v.first ∧ Pair p (!v.t) a v.u v.second ∧
    Pair p (!v.u) b c v.third

def write (p r q a b c : Bool) : Fields :=
  let t := r && !q
  let u := t && !a
  ⟨t,u,splitBit p (!r) t,splitBit p a u,splitBit p b c⟩

theorem fill (p r q a b c : Bool) :
    Test p r q a b c (write p r q a b c) ↔
      (p = true → r = true → q = true ∨ a = true ∨ b = true ∨ c = true) := by
  simp only [Test,write,simplify]
  cases p <;> cases r <;> cases q <;> cases a <;> simp

theorem read {q a b c : Bool} {v : Fields} (h : Test true true q a b c v) :
    q = true ∨ a = true ∨ b = true ∨ c = true := by
  obtain ⟨h1,h2,h3⟩ := h
  rcases necessary _ _ _ _ _ h1 rfl with k|k|k
  · exact .inl k
  · contradiction
  rcases necessary _ _ _ _ _ h2 rfl with j|j|j
  · simp [k] at j
  · exact .inr (.inl j)
  rcases necessary _ _ _ _ _ h3 rfl with l|l
  · simp [j] at l
  exact .inr (.inr l)

/-- On a disabled copy all ordinary bits are arbitrary. Each split
wire varies with one local literal, independently of the external q. -/
theorem disabled : ∀ q r a b c v : Bool,
    Test false r q a b c ⟨v,v,!r,a,b⟩ := by
  simp [Test,Pair]

variable {I X Z : Type} (absent : I → Bool) (eval : X → Z → I → Fin 3 → Bool)

def Example (x : X) (z : Z) := ∀ i, absent i = true ∨
    eval x z i 0 = true ∨ eval x z i 1 = true ∨ eval x z i 2 = true

def Accept (x : X) (z : Z) (a : I → Fields) :=
  ∀ i, Test true true (absent i) (eval x z i 0) (eval x z i 1) (eval x z i 2) (a i)

theorem same (x : X) (z : Z) : Example absent eval x z ↔ ∃ a, Accept absent eval x z a := by
  constructor
  · intro h
    refine ⟨fun i => write true true (absent i) (eval x z i 0) (eval x z i 1) (eval x z i 2),?_⟩
    exact fun i => (fill ..).mpr (fun _ _ => h i)
  rintro ⟨a,h⟩ i
  exact read (h i)

/-- The counterexample need not be common to the different words. -/
theorem simultaneous {R : Type} (live : Finset R) (word : R → X) :
    (∀ r ∈ live, ∃ z, Example absent eval (word r) z) ↔
      ∃ a : ↥live → Z × (I → Fields),
        ∀ r, Accept absent eval (word r.val) (a r).1 (a r).2 := by
  constructor
  · intro h
    have each (r : ↥live) : ∃ a : Z × (I → Fields),
        Accept absent eval (word r.val) a.1 a.2 := by
      obtain ⟨z,t⟩ := h _ r.property
      obtain ⟨a,ha⟩ := (same ..).mp t
      exact ⟨(z,a),ha⟩
    exact Classical.axiomOfChoice each
  rintro ⟨a,h⟩ r hr
  exact ⟨_,(same ..).mpr ⟨_,h ⟨r,hr⟩⟩⟩

end Leaf

end Knowing.ProofCut
