import Knowing.BlockFlow
import Mathlib.Data.Finset.Max

/-!
# A sequence of paths with small cuts consisting of finished arcs

An arc appears upon first use. All arcs with the same last use carry the
same small matrix. We never need independence between occurrences of a block.
-/

noncomputable section
namespace Knowing.Inversions
open Finset Matching
open scoped Classical

structure Routes (U : Type) (L : ℕ) where
  len : ℕ
  long : 0 < len
  src : U
  dst : U
  node : ℕ → ℕ → U
  level : U → ℕ
  rank : ∀ t < L, ∀ i ≤ len, level (node t i) = i
  start : ∀ t < L, node t 0 = src
  stop : ∀ t < L, node t len = dst

namespace Routes

variable {U V : Type} {L w z : ℕ} (A : Routes U L)

def Uses (t : ℕ) (x y : U) :=
  ∃ j < A.len, A.node t j = x ∧ A.node t (j+1) = y

def Started (t : ℕ) (x y : U) := ∃ j < L, j ≤ t ∧ A.Uses j x y
def Spent (t : ℕ) (x y : U) := ∀ j < L, A.Uses j x y → j ≤ t

def Cuts (w : ℕ) := ∀ t < L, ∃ R : Finset U, ∃ C : Finset (U × U),
  A.src ∈ R ∧ A.dst ∉ R ∧ C.card ≤ w ∧
  ∀ x y, A.Started t x y → x ∈ R → y ∉ R → (x,y) ∈ C ∧ A.Spent t x y

def times (x y : U) := (range L).filter fun t => A.Uses t x y

theorem mem_times {t : ℕ} {x y : U} : t ∈ A.times x y ↔ t < L ∧ A.Uses t x y := by
  simp [times]

def last (x y : U) : Fin (L+1) :=
  if h : (A.times x y).Nonempty then
    ⟨(A.times x y).max' h, Nat.lt_succ_of_lt ((A.mem_times.mp (max'_mem _ h)).1)⟩
  else 0

theorem last_ge {t : ℕ} (ht : t < L) {x y : U} (step : A.Uses t x y) :
    t ≤ (A.last x y).val := by
  have h := A.mem_times.mpr ⟨ht,step⟩
  unfold last
  rw [dite_eq_left (show (A.times x y).Nonempty from ⟨_,h⟩)]
  exact le_max' _ _ h

theorem last_le {t : ℕ} {x y : U} (done : A.Spent t x y) :
    (A.last x y).val ≤ t := by
  unfold last
  split
  · rename_i h
    have k := A.mem_times.mp (max'_mem _ h)
    exact done _ k.1 k.2
  exact Nat.zero_le _

theorem forward {t : ℕ} {x y : U} (h : A.Started t x y) :
    A.level y = A.level x + 1 ∧ y ≠ A.src := by
  obtain ⟨u,hu,_,i,hi,rfl,rfl⟩ := h
  rw [A.rank u hu (i+1) hi,A.rank u hu i hi.le]
  refine ⟨rfl,fun eq => ?_⟩
  have a := congrArg A.level (eq.trans (A.start u hu).symm)
  rw [A.rank u hu (i+1) hi,A.rank u hu 0 (by omega)] at a
  omega

def frame (t : ℕ) (F : Fin (L+1) → Graph V) : Blocks U V :=
  fun x y => if A.Started t x y then F (A.last x y)
    else fun i j => i = j ∧ ((x = y ∧ x ≠ A.src) ∨ (x = A.dst ∧ y = A.src))

theorem active {t : ℕ} {x y : U} (h : A.Started t x y) (F : Fin (L+1) → Graph V) :
    A.frame t F x y = F (A.last x y) := by simp [frame,h]

theorem extend {t : ℕ} (F : Fin (L+1) → Graph V) :
    ∀ x y i j, A.frame t F x y i j → A.frame (t+1) F x y i j := by
  intro x y i j
  by_cases h : A.Started (t+1) x y
  · rw [A.active h]
    by_cases e : A.Started t x y
    · rw [A.active e]; exact id
    have f := A.forward h
    have ne : x ≠ y := by intro eq; subst y; omega
    simp [frame,e,ne,f.2]
  have no : ¬A.Started t x y := by
    rintro ⟨u,hu,lt,a⟩
    exact h ⟨u,hu,Nat.le.step lt,a⟩
  simp [frame,h,no]

variable [Fintype U]

theorem open_path {t : ℕ} (ht : t < L) (F : Fin (L+1) → Graph V)
    (good : ∀ i : Fin (L+1), t ≤ i.val → perfect (F i)) :
    perfect (matrix (A.frame t F)) := by
  apply send _ (A.node t) _ (A.rank t ht)
  · intro i hi
    have arc : A.Uses t (A.node t i) (A.node t (i+1)) := ⟨i,hi,rfl,rfl⟩
    rw [A.active (t:=t) ⟨t,ht,le_rfl,arc⟩]
    exact good _ (A.last_ge ht arc)
  · rw [A.start t ht,A.stop t ht]
    have no : ¬A.Started t A.dst A.src := fun h => (A.forward h).2 rfl
    exact ⟨Equiv.refl _,by simp [frame,no]⟩
  intro i hi
  rw [A.start t ht] at hi
  have no : ¬A.Started t i i := by
    intro h
    have := (A.forward h).1
    omega
  exact ⟨Equiv.refl _,by simp [frame,no,hi]⟩

theorem closed_path [Fintype V] {t : ℕ} (ht : t < L) (F : Fin (L+1) → Graph V)
    (bad : ∀ i : Fin (L+1), i.val ≤ t → Thin z (F i))
    (cuts : A.Cuts w) (size : w*z < Fintype.card V) :
    ¬perfect (matrix (A.frame t F)) := by
  obtain ⟨R,C,src,dst,width,cross⟩ := cuts _ ht
  let D := C.filter fun e => A.Started t e.1 e.2 ∧ A.Spent t e.1 e.2
  apply barrier _ A.src R src D (z:=z)
  · intro e he
    obtain ⟨live,done⟩ := (mem_filter.mp he).2
    rw [A.active live]
    exact bad _ (A.last_le done)
  · intro i hi j a b h
    by_cases live : A.Started t i j
    · by_cases hj : j ∈ R
      · exact Or.inl (mem_erase.mpr ⟨(A.forward live).2,hj⟩)
      obtain ⟨e,done⟩ := cross _ _ live hi hj
      exact Or.inr (mem_filter.mpr ⟨e,live,done⟩)
    obtain ⟨_,(⟨rfl,ne⟩|⟨rfl,_⟩)⟩ := (show a = b ∧
      ((i = j ∧ i ≠ A.src) ∨ (i = A.dst ∧ j = A.src)) by simpa only [frame,live,ite_false] using h)
    · exact Or.inl (mem_erase.mpr ⟨ne,hi⟩)
    exact (dst hi).elim
  exact lt_of_le_of_lt (Nat.mul_le_mul_right z ((card_filter_le ..).trans width)) size

end Routes
end Knowing.Inversions
