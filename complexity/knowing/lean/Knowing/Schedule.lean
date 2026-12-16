import Knowing.Doors
import Mathlib.Algebra.BigOperators.Fin

/-! # Packing the routes into short layers

There are d phases and 2^k words per phase. The number of vertices is
at most (3k+2)(d+1) + 4·2^k, allowing d to be chosen close to 2^k/k.
-/

noncomputable section
namespace Knowing.Inversions.Layers
open Finset
open scoped Classical

abbrev Node (k d : ℕ) := Σ i : Fin (3*k+2), Fin (width k d i.val)
def length (k d : ℕ) := d * 2^k
def phase (k t : ℕ) := t / 2^k
def word (k t : ℕ) := t % 2^k
def address (k t i : ℕ) := pos k (phase k t) (word k t) i
def space (k d : ℕ) := (3*k+2)*(d+1) + 4*2^k

variable {k d t u i : ℕ}

theorem sum_width (a j : ℕ) : ∑ i ∈ range j, 2 * (a / 2^i) ≤ 4*a := by
  induction j generalizing a with
  | zero => simp
  | succ j ih =>
    rw [sum_range_succ']
    have step (i : ℕ) : a / 2^(i+1) = a / 2 / 2^i := by
      rw [Nat.div_div_eq_div_mul,pow_succ,mul_comm 2]
    simp_rw [step,pow_zero,Nat.div_one]
    have := ih (a/2)
    omega

theorem nodes (k d : ℕ) : Fintype.card (Node k d) ≤ space k d := by
  simp only [Node,Fintype.card_sigma,Fintype.card_fin]
  rw [Fin.sum_univ_eq_sum_range (width k d)]
  unfold width
  rw [sum_add_distrib,sum_const,card_range,smul_eq_mul]
  apply Nat.add_le_add_left
  let f := fun i => if i ≤ k then 0 else 2 * (2^k / 2^(i-(k+1)))
  change ∑ i ∈ range (3*k+2), f i ≤ 4*2^k
  rw [show 3*k+2=k+1+(2*k+1) by omega,sum_range_add]
  have left : ∑ i ∈ range (k+1), f i = 0 := by
    exact sum_eq_zero fun i hi => ite_eq_left (Nat.le_of_lt_succ (mem_range.mp hi))
  rw [left,Nat.zero_add]
  have eq (i : ℕ) : f (k+1+i) = 2 * (2^k / 2^i) := by
    simp [f,show ¬ k+1+i ≤ k by omega]
  simp_rw [eq]
  exact sum_width ..

theorem mod_lt (k t : ℕ) : word k t < 2^k := Nat.mod_lt _ (Nat.two_pow_pos _)
theorem div_lt (ht : t < length k d) : phase k t < d :=
  (Nat.div_lt_iff_lt_mul (Nat.two_pow_pos _)).mpr ht

theorem split (k t : ℕ) : 2^k * phase k t + word k t = t := Nat.div_add_mod _ _

theorem before (le : u ≤ t) (k : ℕ) :
    Before (phase k u) (word k u) (phase k t) (word k t) := by
  refine ⟨Nat.div_le_div_right le,fun eq => ?_⟩
  have h := split k u
  rw [eq] at h
  have := split k t
  omega

theorem time_le (h : Before (phase k u) (word k u) (phase k t) (word k t)) :
    u ≤ t := by
  have a := split k u
  have b := split k t
  rcases lt_or_eq_of_le h.1 with lt|eq
  · have m := Nat.mul_le_mul_left (2^k) (Nat.succ_le_of_lt lt)
    rw [Nat.mul_succ] at m
    have := mod_lt k u
    omega
  have := h.2 eq
  rw [eq] at a
  omega

def base (k d i : ℕ) : Fin (width k d i) := ⟨0,by unfold width; omega⟩

def atStep (k d t i : ℕ) : Node k d :=
  if h : t < length k d ∧ i ≤ 3*k+1 then
    ⟨⟨i,Nat.lt_succ_of_le h.2⟩,⟨address k t i,bound (div_lt h.1) (mod_lt _ _) i⟩⟩
  else ⟨0,base k d 0⟩

theorem coords (ht : t < length k d) (hi : i ≤ 3*k+1) :
    (atStep k d t i).1.val = i ∧ (atStep k d t i).2.val = address k t i := by
  unfold atStep
  rw [dite_eq_left (And.intro ht hi)]
  exact ⟨rfl,rfl⟩

theorem place_eq {x y : Node k d} (a : x.1.val = y.1.val) (b : x.2.val = y.2.val) :
    x = y := by
  rcases x with ⟨i,x⟩
  rcases y with ⟨j,y⟩
  obtain rfl : i = j := Fin.ext a
  exact congrArg (Sigma.mk i) (Fin.ext b)

def schedule (k d : ℕ) (_p : 0 < k) (h : d ≤ 2^k) : Routes (Node k d) (length k d) where
  len := 3*k+1
  long := by omega
  src := ⟨0,base k d 0⟩
  dst := ⟨⟨3*k+1,by omega⟩,base k d (3*k+1)⟩
  node := atStep k d
  level := fun x => x.1.val
  rank _ ht _ hi := (coords ht hi).1
  start := by
    intro t ht
    apply place_eq (coords ht (Nat.zero_le _)).1
    rw [(coords ht (Nat.zero_le _)).2]
    simp [address,pos,small ((div_lt ht).trans_le h),base]
  stop := by
    intro t ht
    apply place_eq (coords ht le_rfl).1
    rw [(coords ht le_rfl).2]
    simp [address,right_pos (mod_lt _ _) (show 2*k+1 ≤ 3*k+1 by omega),
      show 3*k+1-(2*k+1)=k by omega,small ((div_lt ht).trans_le h),base]

def Region (k t : ℕ) (x : Node k d) := keep k (phase k t) (word k t) x.1.val x.2.val

variable (p : 0 < k) (h : d ≤ 2^k)

theorem source (ht : t < length k d) : Region k t (schedule k d p h).src := by
  change keep k _ _ 0 0
  simp [keep,small ((div_lt ht).trans_le h)]

theorem sink (ht : t < length k d) : ¬Region k t (schedule k d p h).dst := by
  change ¬keep k _ _ (3*k+1) 0
  rw [right_keep p (mod_lt _ _) (by omega),show 3*k+1-(2*k+1)=k by omega,
    small ((div_lt ht).trans_le h)]
  exact lt_irrefl _

theorem endpoints {x y : Node k d} (ht : t < length k d)
    (a : (schedule k d p h).Uses t x y) :
    x.1.val < 3*k+1 ∧ y.1.val = x.1.val+1 ∧ x.2.val = address k t x.1.val ∧
      y.2.val = address k t (x.1.val+1) := by
  change ∃ i < 3*k+1, atStep k d t i = x ∧ atStep k d t (i+1) = y at a
  obtain ⟨i,lt,rfl,rfl⟩ := a
  obtain ⟨a,b⟩ := coords ht lt.le
  obtain ⟨c,d⟩ := coords ht lt
  rw [b,d,a,c]
  exact ⟨lt,rfl,rfl,rfl⟩

end Knowing.Inversions.Layers
