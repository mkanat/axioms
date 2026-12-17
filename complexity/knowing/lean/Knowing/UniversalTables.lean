import Knowing.ReadTrees

/-! # Combining tables on the two answers to a membership question -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

def Attain (q k n : ℕ) :=
  ∃ (A I : Type) (_ : Fintype I) (M : I → Finset A),
    Fintype.card I = n ∧ (∀ i, (M i).card ≤ k) ∧ Universal M q

variable {q k m n : ℕ}

theorem singleton (q k : ℕ) : Attain q k 1 := by
  refine ⟨Unit,Unit,inferInstance,fun _ => ∅,by simp,by simp,fun f => ?_⟩
  exact ⟨.leaf (f ()),Nat.zero_le _,fun i => rfl⟩

theorem fork (left : Attain q (k+1) m) (right : Attain q k n) :
    Attain (q+1) (k+1) (m+n) := by
  obtain ⟨A,I,_,M,x,small,l⟩ := left
  obtain ⟨B,J,_,N,y,tiny,r⟩ := right
  let f : A → Option (A ⊕ B) := fun a => some (.inl a)
  let g : B → Option (A ⊕ B) := fun b => some (.inr b)
  let V : I ⊕ J → Finset (Option (A ⊕ B)) := Sum.elim (fun i => (M i).image f)
    (fun j => insert none ((N j).image g))
  refine ⟨_,_,inferInstance,V,by simp [x,y],?_,?_⟩
  · rintro (i|j)
    · exact card_image_le.trans (small i)
    exact (card_insert_le ..).trans (Nat.succ_le_succ (card_image_le.trans (tiny j)))
  intro w
  obtain ⟨L,p,h⟩ := l (fun i => w (.inl i))
  obtain ⟨R,s,e⟩ := r (fun j => w (.inr j))
  refine ⟨.test none (L.rename f) (R.rename g),?_,?_⟩
  · rw [Tree.depth,Tree.depth_rename,Tree.depth_rename]
    exact Nat.succ_le_succ (max_le p s)
  rintro (i|j)
  · have no : none ∉ V (.inl i) := by simp [V,f]
    rw [Tree.eval,ite_eq_right no,← h i]
    apply Tree.eval_rename
    intro a
    simp [V,f]
  have hit : none ∈ V (.inr j) := mem_insert_self ..
  rw [Tree.eval,ite_eq_left hit,← e j]
  apply Tree.eval_rename
  intro b
  simp [V,g]

def family (k : ℕ) : Option (Fin (bits k)) → Finset (Finset (Fin (bits k)))
  | none => ∅
  | some i => univ.filter fun S => i ∈ S

theorem family_cost (k : ℕ) (i : Option (Fin (bits k))) : (family k i).card ≤ k := by
  cases i with
  | none => exact Nat.zero_le _
  | some i =>
    have large : 1 < k+1 := by
      have pos : 0 < bits k := (Nat.zero_le _).trans_lt i.isLt
      by_contra! bad
      rw [bits,Nat.clog_of_right_le_one bad] at pos
      omega
    have cap : 2^(bits k - 1) ≤ k := Nat.le_of_lt_succ (Nat.pow_pred_clog_lt_self 2 large)
    apply le_trans _ cap
    let T := (univ : Finset (Fin (bits k))).erase i
    have count : T.powerset.card = 2^(bits k - 1) := by simp [T,card_erase_of_mem]
    rw [← count]
    apply card_le_card_of_injOn (fun S => S.erase i)
    · exact fun S _ => mem_powerset.mpr (erase_subset_erase _ (subset_univ _))
    intro S h U e same
    rw [← insert_erase (mem_filter.mp h).2,← insert_erase (mem_filter.mp e).2]
    exact congrArg (insert i) same

theorem first (k : ℕ) : Attain 1 k (bits k+1) := by
  refine ⟨_,_,inferInstance,family k,by simp,family_cost k,?_⟩
  intro f
  let S := univ.filter fun i => f (some i) ≠ f none
  refine ⟨.test S (.leaf (f none)) (.leaf (!f none)),le_rfl,?_⟩
  rintro (_|i)
  · simp [family,Tree.eval]
  simp [family,S,Tree.eval]
  cases f (some i) <;> cases f none <;> decide

end Knowing.Capacity
