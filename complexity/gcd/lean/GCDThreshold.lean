import GCDOptimum

/-! A finite prefix tree for finding exact optimal work on a bounded
range. The endpoint evaluations belong to construction of the tree. -/
namespace ReasonGCD.Threshold
open Optimum Compatibility

inductive Tree
  | answer (v : ℕ)
  | read (zero one : Tree)
  deriving Repr

def Tree.tests : Tree → ℕ
  | .answer _ => 0
  | .read l r => 1 + l.tests + r.tests

def Tree.depth : Tree → ℕ
  | .answer _ => 0
  | .read l r => 1 + max l.depth r.depth

def Tree.run : Tree → List Bool → ℕ
  | .answer v, _ => v
  | .read _ _, [] => 0 -- unreachable on words of the specified length
  | .read l _, false :: xs => l.run xs
  | .read _ r, true :: xs => r.run xs

def build (f : ℕ → ℕ) (lo : ℕ) : ℕ → Tree
  | 0 => .answer (f lo)
  | d+1 => if f lo = f (lo + 2^(d+1) - 1) then .answer (f lo)
    else .read (build f lo d) (build f (lo + 2^d) d)

theorem digits (bs : List Bool) : binary bs < 2^bs.length := by
  induction bs with
  | nil => simp [binary]
  | cons b bs ih =>
    cases b <;> simp only [List.length_cons,pow_succ,binary] <;> omega

variable (f : ℕ → ℕ)

theorem correct (mono : Monotone f) (lo : ℕ) (bs : List Bool) :
    (build f lo bs.length).run bs = f (lo + binary bs) := by
  induction bs generalizing lo with
  | nil => simp [build,Tree.run,binary]
  | cons b bs ih =>
    rw [List.length_cons,build]
    split
    · rename_i same
      rw [Tree.run]
      have le := digits (b :: bs)
      rw [List.length_cons] at le
      exact le_antisymm (mono (by omega)) ((mono (show lo + binary (b :: bs) ≤
        lo + 2^(bs.length+1)-1 by omega)).trans same.ge)
    · cases b <;> simp only [Tree.run,ih,binary,Nat.add_assoc]

theorem path (lo d : ℕ) : (build f lo d).depth ≤ d := by
  induction d generalizing lo with
  | zero => simp [build,Tree.depth]
  | succ d ih =>
    rw [build]
    split
    · simp [Tree.depth]
    · rw [Tree.depth]
      have := ih lo
      have := ih (lo + 2^d)
      omega

/-- Charge each split to one increase of the answer on its interval.
Increases of sibling intervals count disjointly. -/
theorem small (mono : Monotone f) (lo d : ℕ) :
    (build f lo d).tests ≤ d * (f (lo + 2^d - 1) - f lo) := by
  induction d generalizing lo with
  | zero => simp [build,Tree.tests]
  | succ d ih =>
    rw [build]
    split
    · simp [Tree.tests]
    · rename_i diff
      rw [Tree.tests]
      have pos : 0 < 2^d := by positivity
      have x := mono (show lo ≤ lo + 2^d - 1 by omega)
      have y := mono (show lo + 2^d - 1 ≤ lo + 2^d by omega)
      have z := mono (show lo + 2^d ≤ lo + 2^(d+1) - 1 by rw [pow_succ]; omega)
      have l := ih lo
      have r := ih (lo+2^d)
      rw [show lo+2^d+2^d-1 = lo+2^(d+1)-1 by rw [pow_succ]; omega] at r
      have add := Nat.add_le_add l r
      rw [← Nat.mul_add] at add
      have both := add.trans (Nat.mul_le_mul_left d (show
        (f (lo+2^d-1)-f lo)+(f (lo+2^(d+1)-1)-f (lo+2^d)) ≤
          f (lo+2^(d+1)-1)-f lo by omega))
      rw [Nat.succ_mul]
      omega

/-- The length scan can jump directly to the branch for implicit leading
zeroes. No zeroes need to be written or read at execution. -/
def skip : ℕ → Tree → Tree
  | 0, t => t
  | _+1, .answer v => .answer v
  | k+1, .read l _ => skip k l

theorem padded (t : Tree) (k : ℕ) (bs : List Bool) :
    (skip k t).run bs = t.run (List.replicate k false ++ bs) := by
  induction k generalizing t with
  | zero => simp [skip]
  | succ k ih => cases t <;> simp [skip,List.replicate_succ,Tree.run,ih]

theorem same_number (k : ℕ) (bs : List Bool) :
    binary (List.replicate k false ++ bs) = binary bs := by
  induction k with
  | zero => simp
  | succ k ih => simp [List.replicate_succ,binary,ih]

def dispatch (m : ℕ) (bs : List Bool) :=
  if bs.length ≤ m then (skip (m - bs.length) (build f 0 m)).run bs
  else f (binary bs)

theorem everywhere (mono : Monotone f) (m : ℕ) (bs : List Bool) :
    dispatch f m bs = f (binary bs) := by
  unfold dispatch
  split
  · rename_i h
    rw [padded]
    have ht := correct f mono 0 (List.replicate (m-bs.length) false ++ bs)
    simpa [Nat.sub_add_cancel h,same_number] using ht
  · rfl

/-- Instance of the compiler for the minimum defined by the paper's
per-run accounting. The caller can compute f by testing to first success. -/
theorem optimum {W A O : Type} (g : Rules W A O) (S : Cases W)
    (solved : ∀ n, IsLeast {w | possible g S n w} (f n)) (m : ℕ) :
    (∀ bs, IsLeast {w | possible g S (binary bs) w} (dispatch f m bs)) ∧
    (build f 0 m).tests ≤ m * f (2^m-1) ∧ (build f 0 m).depth ≤ m := by
  have mono : Monotone f := fun i j h => Optimum.monotone g S h (solved i) (solved j)
  refine ⟨fun bs => ?_,?_,path f 0 m⟩
  · rw [everywhere f mono]
    exact solved _
  · simpa using (small f mono 0 m).trans
      (Nat.mul_le_mul_left m (Nat.sub_le _ _))

end ReasonGCD.Threshold
