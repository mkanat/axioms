import Knowing.ColumnCost

/-! # What a collision certifies, for either polarity -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch

/-- A tester may only be correct within a single class. The pivot for
checking the class is one of the entries, on the left. -/
abbrev Related := Word × Word → Bool
abbrev Encoder := List Word → Word

/-- On a pair of equal-arity lists, an exceptional answer at one
position versus none must have distinguishable outputs. -/
def Separates (D : Word → Bool) (b : Bool) (R : Related) (f : Encoder) : Prop :=
  ∀ (t : ℕ) (j : Fin t) (u v : Fin t → Word),
    (∀ i, R (u j,u i) = true ∧ R (u j,v i) = true) →
    D (u j) = b → (∀ i, (i ≠ j → D (u i) ≠ b) ∧ D (v i) ≠ b) →
    f (List.ofFn u) ≠ f (List.ofFn v)

/-- Two arrays. The verifier only uses a common initial segment.
The first field is the length minus one and the second is the proposed slot. -/
abbrev Evidence (X : Type) (m : ℕ) :=
  Fin (m+1) × Fin (m+1) × (Fin (m+1) → X) × (Fin (m+1) → X)

variable {X : Type} {m : ℕ} {D : Word → Bool} {b : Bool} {R : Related} {f : Encoder}

def restrictTo (t : Fin (m+1)) (a : Fin (m+1) → X) (i : Fin (t.val+1)) :=
  a ⟨i.val,i.isLt.trans_le t.isLt⟩

def answer (w : Evidence X m) := w.2.2.1 w.2.1

def contents (q : X → Word) (t : Fin (m+1)) (a : Fin (m+1) → X) :=
  List.ofFn (fun i => q (restrictTo t a i))

def Pass (q : X → Word) (R : Related) (f : Encoder) (w : Evidence X m) : Prop :=
  w.2.1.val ≤ w.1.val ∧
  (∀ i : Fin (m+1), i.val ≤ w.1.val →
    R (q (answer w),q (w.2.2.1 i)) = true ∧
    R (q (answer w),q (w.2.2.2 i)) = true ∧
    (i ≠ w.2.1 → w.2.2.1 i ≠ answer w) ∧ w.2.2.2 i ≠ answer w) ∧
  f (contents q w.1 w.2.2.1) = f (contents q w.1 w.2.2.2)

/-- Every accepted certificate rules out a particular answer vector.
There is no short-output or all-negative hypothesis in this direction. -/
theorem Pass.excludes [DecidableEq X] {q : X → Word} {w : Evidence X m}
    (check : Pass q R f w) (sound : Separates D b R f) :
    ∃ z, D (q z) ≠ if z = answer w then b else !b := by
  by_contra! same
  obtain ⟨fit,pairs,eq⟩ := check
  let j : Fin (w.1.val+1) := ⟨w.2.1.val,Nat.lt_succ_of_le fit⟩
  let a := restrictTo w.1 w.2.2.1
  let c := restrictTo w.1 w.2.2.2
  apply sound _ j (fun i => q (a i)) (fun i => q (c i)) _ _ _ eq
  · intro i
    obtain ⟨left,right,_⟩ := pairs ⟨i.val,i.isLt.trans_le w.1.isLt⟩ (Nat.le_of_lt_succ i.isLt)
    exact ⟨left,right⟩
  · change D (q (answer w)) = b
    rw [same,ite_eq_left rfl]
  intro i
  let k : Fin (m+1) := ⟨i.val,i.isLt.trans_le w.1.isLt⟩
  obtain ⟨_,_,left,right⟩ := pairs k (Nat.le_of_lt_succ i.isLt)
  change (i ≠ j → D (q (w.2.2.1 k)) ≠ b) ∧ D (q (w.2.2.2 k)) ≠ b
  constructor
  · intro ne
    have diff := left (fun h => ne (Fin.ext (show k.val = w.2.1.val from congrArg Fin.val h)))
    rw [same,ite_eq_right diff]
    cases b <;> decide
  rw [same,ite_eq_right right]
  cases b <;> decide

def single (b : Bool) : Patterns := fun _ p => if p.1 = p.2 then b else !b

theorem single_fast (b : Bool) : Point unary (single b) := by
  have d := inner unary (fun k => Masks k × Masks k)
  exact (d.fst.eq d.snd).choose (fixed b) (fixed (!b))

end Knowing.Compression
