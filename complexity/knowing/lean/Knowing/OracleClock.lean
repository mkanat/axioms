import Knowing.UniversalMasks
import Mathlib.Data.Fintype.Pi

/-! # Turning finite events into a sequence with no unassigned times -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cells

abbrev Point := ℕ → Bool
abbrev Block (m : ℕ) := Fin m → Bool
abbrev Word := Σ m, Block m

def cut (m : ℕ) (x : Point) : Block m := fun j => x j
def extend {m : ℕ} (u : Block m) : Point := fun i => if h : i < m then u ⟨i,h⟩ else false

theorem cut_extend {m r : ℕ} (le : m ≤ r) (x : Point) :
    cut m (extend (cut r x)) = cut m x := by
  funext i
  simp [cut,extend,lt_of_lt_of_le i.isLt le]

theorem cut_self {m : ℕ} (u : Block m) : cut m (extend u) = u := by
  funext i
  simp [cut,extend,i.isLt]

/-- Only successful words use their slot. No effective upper bound on the
last slot of a given level is required in the construction. -/
structure Clock where
  slot : Word → ℕ
  unique : Function.Injective slot
  late : ∀ w, w.1 ≤ slot w

variable (c : Clock) (ok : Word → Prop)

def done (n : ℕ) : Prop := ∃ w, ok w ∧ c.slot w = n

def table (n : ℕ) : Finset ℕ := (range (n+1)).filter (done c ok)
def last (n : ℕ) : ℕ := (table c ok n).sup id

def read (n : ℕ) : Point :=
  if h : done c ok n then extend h.choose.2 else fun _ => false

def row (n : ℕ) := read c ok (last c ok n)

theorem read_at (w : Word) (h : ok w) :
    read c ok (c.slot w) = extend w.2 := by
  have d : done c ok (c.slot w) := ⟨w,h,rfl⟩
  rw [read,dite_eq_left d,c.unique d.choose_spec.2]

theorem last_bounds {k n : ℕ} (d : done c ok k) (le : k ≤ n) :
    k ≤ last c ok n ∧ last c ok n ≤ n ∧ done c ok (last c ok n) := by
  have hk : k ∈ table c ok n :=
    mem_filter.mpr ⟨mem_range.mpr (Nat.lt_succ_of_le le),d⟩
  have hn : (table c ok n).Nonempty := ⟨k,hk⟩
  have end_in : last c ok n ∈ table c ok n := by
    obtain ⟨x,hx,he⟩ := exists_mem_eq_sup (table c ok n) hn (id : ℕ → ℕ)
    unfold last
    rw [he]
    exact hx
  obtain ⟨lt,good⟩ := mem_filter.mp end_in
  exact ⟨le_sup (f:=id) hk,Nat.le_of_lt_succ (mem_range.mp lt),good⟩

theorem row_at (w : Word) (h : ok w) :
    row c ok (c.slot w) = extend w.2 := by
  have d : done c ok (c.slot w) := ⟨w,h,rfl⟩
  obtain ⟨ge,le,_⟩ := last_bounds c ok d le_rfl
  rw [row,le.antisymm ge,read_at c ok w h]

theorem early (b : ℕ) : ∃ k, ∀ w : Word, w.1 < b → c.slot w ≤ k := by
  let bound (r : ℕ) := univ.sup (fun u : Block r => c.slot ⟨r,u⟩)
  refine ⟨(range b).sup bound,?_⟩
  rintro ⟨r,u⟩ lt
  exact le_trans (le_sup (f:=fun x : Block r => c.slot ⟨r,x⟩) (mem_univ u))
    (le_sup (f:=bound) (mem_range.mpr lt))

/-- Repeating a row during every gap introduces no new recurrent pattern. -/
theorem eventual (busy : ∀ b, ∃ w : Word, b ≤ w.1 ∧ ok w) (D : Point → Prop)
    (b : ℕ) (live : ∀ w : Word, b ≤ w.1 → ok w → D (extend w.2)) :
    ∃ k, ∀ n ≥ k, D (row c ok n) := by
  obtain ⟨k,hk⟩ := early c b
  obtain ⟨w,hw,h⟩ := busy (k+1)
  refine ⟨c.slot w,fun n hn => ?_⟩
  obtain ⟨ge,_,v,good,eq⟩ := last_bounds c ok ⟨w,h,rfl⟩ hn
  have large : b ≤ v.1 := by
    by_contra! lt
    have := hk v lt
    have later := c.late w
    omega
  rw [row,←eq,read_at c ok v good]
  exact live v large good

end Cells

end Knowing.MarkedOracle
