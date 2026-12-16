import Knowing.Scores
import Mathlib.Logic.Relation

/-! # Forced strict answers at depth one reduce to a single directed path -/

noncomputable section
namespace Knowing.Order
open Relation ReasonSpace ReasonSpace.Paper
open scoped Classical

variable {I : Type}

abbrev Symbol (I : Type) := I × Bool
abbrev ListOfTests (I : Type) := Bool → I → I → Prop

def flip (v : Symbol I) : Symbol I := (v.1,!v.2)

def val (x : I → ℝ) (v : Symbol I) := if v.2 then x v.1 else -x v.1

inductive Edge (R : ListOfTests I) : Symbol I → Symbol I → Prop where
  | left {b i j} (h : R b i j) : Edge R (i,!b) (j,b)
  | right {b i j} (h : R b i j) : Edge R (j,!b) (i,b)

variable {R : ListOfTests I} {u v : Symbol I}

theorem reflect (h : Edge R u v) : Edge R (flip v) (flip u) := by
  cases h with
  | left h => simp [flip]; exact .right h
  | right h => simp [flip]; exact .left h

def Fits (R : ListOfTests I) (x : I → ℝ) := ∀ u v, Edge R u v → val x u < val x v

theorem path {x : I → ℝ} (h : Fits R x) (e : ReflTransGen (Edge R) u v) :
    u = v ∨ val x u < val x v := by
  induction e with
  | refl => exact Or.inl rfl
  | @tail a b _ ab ih =>
    have k := h a b ab
    exact .inr (lt_of_le_of_lt (ih.elim (fun eq => (congrArg (val x) eq).le) LT.lt.le) k)

/-- Add a common amount on the part reachable from -q. Subtract the
reflected amount so that the two values of a symbol are still opposites. -/
theorem avoid {x : I → ℝ} (h : Fits R x) (i : I)
    (no : ¬ReflTransGen (Edge R) (i,false) (i,true)) : ∃ y, Fits R y ∧ y i < 0 := by
  let d := max (x i) 0 + 1
  have pos : 0 < d := add_pos_of_nonneg_of_pos (le_max_right _ _) zero_lt_one
  let k := fun z => if ReflTransGen (Edge R) (i,false) z then d else 0
  have up (a b : Symbol I) (ab : Edge R a b) : k a ≤ k b := by
    unfold k
    split
    · rename_i r
      rw [ite_eq_left (r.tail ab)]
    split
    · exact pos.le
    exact le_rfl
  let y := fun j => x j + k (j,true) - k (j,false)
  have value (a) : val y a = val x a + k a - k (flip a) := by
    rcases a with ⟨j,b⟩
    cases b <;> simp [val,y,flip]
    ring
  refine ⟨y,fun a b edge => ?_,?_⟩
  · rw [value,value]
    linarith [up a b edge,up _ _ (reflect edge),h a b edge]
  have self : ReflTransGen (Edge R) (i,false) (i,false) := .refl
  simp [y,k,no,self,d]
  linarith [le_max_left (x i) 0]

/-- An individual is represented by the pair of two copies of itself,
which is the very same term in the space representation. -/
def book (R : ListOfTests I) (r : Bool → Term I → Prop) :=
  ∀ b i j, R b i j → r b (.joint (.point i) (.point j))

theorem book_iff (x : I → ℝ) :
    book R (fun b a => Scores.sign b (Scores.value x a)) ↔ Fits R x := by
  constructor
  · intro h a b e
    cases e with
    | @left c i j r | @right c i j r =>
      have t := h c i j r
      cases c <;> simp [Scores.sign,Scores.value,val] at * <;> linarith
  intro h b i j r
  have k := h _ _ (.left r)
  cases b <;> simp [Scores.sign,Scores.value,val] at * <;> linarith

variable [Fintype I]

theorem forced (i : I) (valid : ∃ x, Fits R x) :
    (∀ s : Laws (Label I), book R (Scores.satisfies s) → Scores.satisfies s true (.point i)) ↔
    ReflTransGen (Edge R) (i,false) (i,true) := by
  let T := fun r : Bool → Term I → Prop => book R r ∧ ¬r true (.point i)
  have spec := Scores.profiles T
  constructor
  · intro all
    by_contra no
    obtain ⟨x,h⟩ := valid
    obtain ⟨y,hy,n⟩ := avoid h i no
    obtain ⟨s,hs,bad⟩ := spec.mpr ⟨y,(book_iff y).mpr hy,not_lt.mpr n.le⟩
    exact bad (all s hs)
  intro e s hs
  by_contra bad
  obtain ⟨x,hx,n⟩ := spec.mp ⟨s,hs,bad⟩
  have a := (path ((book_iff x).mp hx) e).resolve_left (by simp)
  simp [val] at a
  exact n (show 0 < x i by linarith)

end Knowing.Order
