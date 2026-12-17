import Knowing.RoomAtNode

/-! # Testing arbitrary subsets of labels placed at internal nodes -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A B I J : Type} {q k n m r : ℕ}

def Anchored (M : I → Finset A) (q : ℕ) :=
  ∀ b : Bool, ∀ f : I → Bool, ∃ T : Tree A,
    T.depth ≤ q ∧ T.eval ∅ = b ∧ ∀ i, T.eval (M i) = f i

def Supports (q k n : ℕ) :=
  ∃ (A I : Type) (_ : Fintype I) (M : I → Finset A),
    Fintype.card I = n ∧ (∀ i, (M i).card ≤ k) ∧ Anchored M q

theorem vacant (q k : ℕ) : Supports q k 0 :=
  ⟨Unit,Empty,inferInstance,fun _ => ∅,by simp,by simp,
    fun b _ => ⟨.leaf b,Nat.zero_le _,rfl,by simp⟩⟩

abbrev Place (A B : Type) (r : ℕ) := Finset (Fin r) ⊕ (A ⊕ B)

def leftKey (a : A) : Place A B r := .inr (.inl a)
def rightKey (b : B) : Place A B r := .inr (.inr b)

def allKeys (A B : Type) (r : ℕ) : Finset (Place A B r) := univ.image Sum.inl

def combine (r : ℕ) (M : I → Finset A) (N : J → Finset B) :
    Fin r ⊕ (I ⊕ J) → Finset (Place A B r)
  | .inl i => (univ.filter fun S : Finset (Fin r) => i ∈ S).image Sum.inl
  | .inr (.inl i) => (M i).image leftKey
  | .inr (.inr j) => allKeys A B r ∪ (N j).image rightKey

theorem key_count (A B : Type) (r : ℕ) : (allKeys A B r).card ≤ 2^r := by
  apply card_image_le.trans
  simp

theorem combine_size {M : I → Finset A} {N : J → Finset B}
    (h : ∀ i, (M i).card ≤ k) (t : ∀ i, (N i).card ≤ m) (cost : m + 2^r ≤ k) :
    ∀ i, (combine r M N i).card ≤ k := by
  rintro (i|i|j)
  · rw [combine]
    exact card_image_le.trans ((card_le_univ _).trans (by
      rw [Fintype.card_finset,Fintype.card_fin]
      omega))
  · exact card_image_le.trans (h i)
  rw [combine]
  exact (card_union_le ..).trans
    ((Nat.add_le_add (key_count ..) (card_image_le.trans (t j))).trans (by omega))

theorem combine_read {M : I → Finset A} {N : J → Finset B}
    (h : Anchored M q) (t : Anchored N q) (r : ℕ) :
    Anchored (combine r M N) (q+1) := by
  intro b f
  obtain ⟨L,dl,zl,cl⟩ := h b (fun i => f (.inr (.inl i)))
  obtain ⟨R,dr,zr,cr⟩ := t (!b) (fun j => f (.inr (.inr j)))
  let S := univ.filter fun i : Fin r => f (.inl i) ≠ b
  let l : A → Place A B r := leftKey
  let g : B → Place A B r := rightKey
  refine ⟨.test (.inl S) (L.rename l) (R.rename g),?_,?_,?_⟩
  · rw [Tree.depth,Tree.depth_rename,Tree.depth_rename]
    exact Nat.succ_le_succ (max_le dl dr)
  · simp only [Tree.eval,notMem_empty,↓reduceIte]
    exact (L.eval_rename (S:=∅) (by simp)).trans zl
  rintro (i|i|j)
  · let V := combine r M N (.inl i)
    have a : (L.rename l).eval V = b :=
      (L.eval_rename (S:=∅) (by simp [l,V,combine,leftKey])).trans zl
    have c : (R.rename g).eval V = !b :=
      (R.eval_rename (S:=∅) (by simp [g,V,combine,rightKey])).trans zr
    have iff : Sum.inl S ∈ V ↔ f (.inl i) ≠ b := by simp [V,S,combine]
    rw [Tree.eval,a,c]
    split
    · next pos =>
        have diff := iff.mp pos
        revert diff
        cases b <;> cases f (.inl i) <;> decide
    · next neg => exact (not_not.mp (mt iff.mpr neg)).symm
  · have no : Sum.inl S ∉ combine r M N (.inr (.inl i)) := by simp [combine,leftKey]
    rw [Tree.eval,ite_eq_right no,← cl]
    apply Tree.eval_rename
    simp [combine,l,leftKey]
  have yes : Sum.inl S ∈ combine r M N (.inr (.inr j)) := by simp [combine,allKeys]
  rw [Tree.eval,ite_eq_left yes,← cr]
  apply Tree.eval_rename
  simp [combine,g,rightKey,allKeys]

end Knowing.Capacity
