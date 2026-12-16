import Knowing.Isolation

/-!
# Sharing one witness register across many source circuits

Split the tag into b digits of at most r bits. One slot per possible
value, with one common witness register per digit. For r = 1 the full
solution set on the promised inputs is affine, bit by bit.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Inversions Inversions.Votes
open scoped Classical

variable {d b r q s : ℕ} {X R : Type}

def digit (i : Fin b) (t : Tag d) (a : Fin r) : Bool :=
  if h : i.val*r + a.val < d then t ⟨i.val*r+a.val,h⟩ else false

def index (b r : ℕ) : (Fin b × Tag r) ≃ Fin (b*2^r) :=
  Fintype.equivFinOfCardEq (by simp [Tag])

def chunks (room : d ≤ b*r) (pos : 0 < r) : Layout d (b*2^r) (Fin b) where
  addr t i := index b r (i,digit i t)
  recover u k t live := by
    intro j hj
    let i : Fin b := ⟨j.val/r,(Nat.div_lt_iff_lt_mul pos).mpr (lt_of_lt_of_le j.isLt room)⟩
    let a : Fin r := ⟨j.val%r,Nat.mod_lt j.val pos⟩
    have eq : i.val*r+a.val = j.val := Nat.div_add_mod' j.val r
    have same (t : Tag d) : digit i t a = t j := by
      unfold digit
      have lt : i.val*r+a.val < d := by omega
      rw [dite_eq_left lt]
      exact congrArg t (Fin.ext eq)
    obtain ⟨v,l,ag,he⟩ := live i
    have pair := (index b r).injective he
    have li : l = i := congrArg Prod.fst pair
    subst l
    have col : (digit i v : Tag r) = digit i t := congrArg Prod.snd pair
    exact ((same t).symm.trans ((congrFun col.symm a).trans (same v))).trans (ag j hj)

def bits (d : ℕ) : Layout d (d*2^1) (Fin d) :=
  chunks (by simp) (by decide)

def full (hd : 0 < d) : Layout d (1*2^d) (Fin 1) :=
  chunks (by simp) hd

/-- Fix a block and a bit in that block. The value is one of two
constants, selected by the corresponding tag bit. -/
theorem selected (v : Table (d*2^1) (Tag q)) (i : Fin d) (j : Fin q) :
    ∃ a b : Bool, ∀ t, block (bits d) v t i j = if t i then b else a := by
  refine ⟨v (index d 1 (i,fun _ => false)) j,v (index d 1 (i,fun _ => true)) j,?_⟩
  intro t
  have eq : (digit i t : Tag 1) = (fun _ => t i) := by
    funext c
    simp [digit]
  simp only [block,bits,chunks,eq]
  cases t i <;> rfl

theorem binary_affine (v : Table (d*2^1) (Tag q)) (x y z : Tag d) (i : Fin d) (j : Fin q) :
    let g := fun t => block (bits d) v t i j
    g (fun a => (x a ^^ y a) ^^ z a) = ((g x ^^ g y) ^^ g z) := by
  obtain ⟨a,b,h⟩ := selected v i j
  simp only [h]
  cases a <;> cases b <;> cases x i <;> cases y i <;> cases z i <;> rfl

theorem chunk_threshold [Fintype R] [Fintype X] (room : d ≤ b*r) (pos : 0 < r)
    (hd : 0 < d) {P : X → Tag q → Prop} {F : Output d (b*2^r) (Fin b) X (Tag q) R}
    (ok : Succeeds (chunks room pos) P F) (size : Fintype.card X * Fintype.card X < 2^s) :
    ∃ (l : List (Signal X)) (h : ℕ), l.length ≤ steps (d*(b*2^r)) s ∧ h ≤ l.length+1 ∧
      (∀ f ∈ l, Probe (chunks room pos) F f) ∧
      (∀ x, (∃! w, P x w) → votes l x < h) ∧ (∀ x, (∀ w, ¬P x w) → h ≤ votes l x) := by
  have hb : 0 < b := by
    by_contra! h
    simp [Nat.eq_zero_of_le_zero h] at room
    omega
  exact threshold hd (Nat.mul_pos hb (Nat.pow_pos (by decide))) ok size

end Knowing.Isolation
