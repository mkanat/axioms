import Knowing.MenuSize

/-!
# The persistent state is a list of menus

A chain at width k with n entries expands a k-bit assignment to k+n
bits. Extending it adds a single entry. Every old entry occupies the
same number of bits as before, independent of the new table.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

structure Chain (k r n : ℕ) where
  entry : (j : Fin n) → Menu (k+j.val) r

namespace Chain

variable {k r n : ℕ}

def tapes (t : Chain k r n) := List.ofFn (fun j => put (t.entry j))

instance : Code (Chain k r n) where
  put t := pack t.tapes
  inj := by
    rintro ⟨a⟩ ⟨b⟩ h
    have eq : tapes ⟨a⟩ = tapes ⟨b⟩ := packed_inj h
    congr 1
    funext i
    apply Code.inj
    simpa [tapes,List.getD_eq_getElem?_getD] using
      (congrArg (fun l => l.getD i.val []) eq)

def blank (k r : ℕ) : Chain k r 0 := ⟨fun j => j.elim0⟩

def castWidth {k' : ℕ} (h : k = k') (m : Menu k r) : Menu k' r := h ▸ m

theorem cast_put {k' : ℕ} (h : k = k') (m : Menu k r) :
    put (castWidth h m) = put m := by subst k'; rfl

def push (t : Chain (k+1) r n) (m : Menu k r) : Chain k r (n+1) :=
  ⟨Fin.cases m (fun j => castWidth (by simp; omega) (t.entry j))⟩

theorem tape_push (t : Chain (k+1) r n) (m : Menu k r) :
    (t.push m).tapes = put m :: t.tapes := by
  rw [tapes,List.ofFn_succ]
  apply congrArg (List.cons (put m))
  apply congrArg (@List.ofFn Word n)
  funext i
  exact cast_put _ (t.entry i)

def follow (t : Chain k r n) (x : Bits k) : (j : ℕ) → Bits (k+j)
  | 0 => x
  | j+1 => if h : j < n then (t.entry ⟨j,h⟩).generate (follow t x j) else ∅

theorem advance (t : Chain k r n) (x : Bits k) (j : ℕ) (h : j < n) :
    t.follow x (j+1) = (t.entry ⟨j,h⟩).generate (t.follow x j) := by
  rw [follow,dite_eq_left h]

theorem cast_generate {k' : ℕ} (h : k = k') (m : Menu k r)
    {x : Bits k'} {y : Bits k} (eq : put x = put y) :
    put ((castWidth h m).generate x) = put (m.generate y) := by
  subst k'
  rw [Code.inj eq]
  rfl

theorem follows (t : Chain (k+1) r n) (m : Menu k r) (x : Bits k) (j : ℕ) (h : j ≤ n) :
    put ((t.push m).follow x (j+1)) = put (t.follow (m.generate x) j) := by
  induction j with
  | zero =>
    rw [advance _ _ 0 (Nat.zero_lt_succ _)]
    rfl
  | succ j ih =>
    rw [advance _ _ _ (Nat.succ_lt_succ h),advance t _ _ h]
    change put (((t.push m).entry (Fin.succ ⟨j,h⟩)).generate _) = _
    exact cast_generate _ _ (ih (by omega))

def expand (t : Chain k r n) (x : Bits k) := put (t.follow x n)

theorem expands (t : Chain (k+1) r n) (m : Menu k r) (x : Bits k) :
    (t.push m).expand x = t.expand (m.generate x) := t.follows m x n le_rfl

theorem size (t : Chain k r n) {d : ℕ} (h : k+n ≤ d) :
    (put t).length ≤ cells d (menuSize d r) := by
  refine le_trans (pack_le t.tapes (menuSize d r) ?_) (Nat.mul_le_mul_right _ ?_)
  · intro w hw
    obtain ⟨j,rfl⟩ := List.mem_ofFn.mp hw
    exact menu_le (t.entry j) (by have := j.isLt; omega)
  simp only [tapes,List.length_ofFn]; omega

end Chain
end Knowing.Fast
