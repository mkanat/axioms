import Knowing.CollisionCheck

/-! # Padding a short collision to the verifier's fixed capacity -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch

variable {X : Type} {m s : ℕ} {R : Related} {f : Encoder} {q : X → Word}

def extendTo (a : Fin (s+1) → X) (i : Fin (m+1)) :=
  if h : i.val < s+1 then a ⟨i.val,h⟩ else a 0

theorem from_arrays (bound : s ≤ m) (a c : Fin (s+1) → X) (j : Fin (s+1))
    (links : ∀ i, R (q (a j),q (a i)) = true ∧ R (q (a j),q (c i)) = true)
    (slot : ∀ i, (i ≠ j → a i ≠ a j) ∧ c i ≠ a j)
    (eq : f (List.ofFn (fun i => q (a i))) = f (List.ofFn (fun i => q (c i)))) :
    ∃ w : Evidence X m, Pass q R f w := by
  let t : Fin (m+1) := ⟨s,by omega⟩
  let k : Fin (m+1) := ⟨j.val,by omega⟩
  let w : Evidence X m := (t,k,extendTo a,extendTo c)
  have target : answer w = a j := by simp [answer,w,k,extendTo,j.isLt]
  have read (b : Fin (s+1) → X) :
      contents q t (extendTo b) = List.ofFn (fun i => q (b i)) := by
    apply congrArg (@List.ofFn Word (s+1))
    funext i
    simp only [restrictTo,extendTo,dite_eq_left (show i.val < s+1 from i.isLt)]
    rfl
  refine ⟨w,Nat.le_of_lt_succ j.isLt,?_,?_⟩
  · intro i h
    let l : Fin (s+1) := ⟨i.val,Nat.lt_succ_of_le h⟩
    have same (b : Fin (s+1) → X) : extendTo b i = b l := dite_eq_left l.isLt
    rw [target]
    change R (q (a j),q (extendTo a i)) = true ∧ R (q (a j),q (extendTo c i)) = true ∧
      (i ≠ k → extendTo a i ≠ a j) ∧ extendTo c i ≠ a j
    rw [same,same]
    exact ⟨(links l).1,(links l).2,fun ne => (slot l).1
      (fun eq => ne (Fin.ext (show l.val = j.val from congrArg Fin.val eq))),(slot l).2⟩
  change f (contents q t (extendTo a)) = f (contents q t (extendTo c))
  rwa [read,read]

/-- In each slot the designated label is either present or replaced
by one common pivot. Distinctness concerns labels, not input words. -/
def select {t : ℕ} (u : Fin (t+1) → X) (x : Masks t) (i : Fin t) :=
  if x i then u i.succ else u 0

def folded {t : ℕ} (f : Encoder) (u : Fin (t+1) → Word) (x : Masks t) :=
  f (List.ofFn (select u x))

theorem select_map {t : ℕ} (u : Fin (t+1) → X) (q : X → Word) (x : Masks t) :
    (fun i => q (select u x i)) = select (q ∘ u) x := by
  funext i
  cases h : x i <;> simp [select,h]

theorem select_slot {t : ℕ} {u : Fin (t+1) → X} (inj : Function.Injective u)
    {x y : Masks t} {j : Fin t} (yes : x j = true) (no : y j = false) (i : Fin t) :
    (i ≠ j → select u x i ≠ select u x j) ∧ select u y i ≠ select u x j := by
  have zero : u 0 ≠ u j.succ := inj.ne (Ne.symm (Fin.succ_ne_zero _))
  have distinct : i ≠ j → u i.succ ≠ u j.succ :=
    fun h => inj.ne (fun e => h (Fin.succ_injective _ e))
  unfold select
  rw [ite_eq_left yes]
  constructor
  · intro ne
    split
    · exact distinct ne
    exact zero
  split
  · rename_i h
    apply distinct
    rintro rfl
    simp [no] at h
  exact zero

theorem direction {t : ℕ} {g : Masks t → Word} (h : ¬ Function.Injective g) :
    ∃ x y j, x j = true ∧ y j = false ∧ g x = g y := by
  unfold Function.Injective at h
  push Not at h
  obtain ⟨x,y,e,ne⟩ := h
  have some : ∃ j, x j ≠ y j := by
    by_contra! same
    exact ne (funext same)
  obtain ⟨j,diff⟩ := some
  cases hx : x j <;> cases hy : y j
  · exact False.elim (diff (hx.trans hy.symm))
  · exact ⟨y,x,j,hy,hx,e.symm⟩
  · exact ⟨x,y,j,hx,hy,e⟩
  exact False.elim (diff (hx.trans hy.symm))

/-- Any failure of injectivity on the cube gives an accepted packet. -/
theorem from_cube {t : ℕ} {u : Fin (t+1) → X}
    (bound : t ≤ m+1) (inj : Function.Injective u)
    (links : ∀ i j, R (q (u i),q (u j)) = true)
    (small : ¬ Function.Injective (folded f (q ∘ u))) :
    ∃ w : Evidence X m, Pass q R f w := by
  obtain ⟨x,y,j,yes,no,eq⟩ := direction small
  cases t with
  | zero => exact Fin.elim0 j
  | succ s =>
    refine from_arrays (Nat.le_of_succ_le_succ bound) (select u x) (select u y) j ?_
      (select_slot inj yes no) ?_
    · intro i
      unfold select
      rw [ite_eq_left yes]
      constructor <;> split <;> exact links _ _
    rw [select_map,select_map]
    exact eq

end Knowing.Compression
