import Knowing.WitnessNames

/-! # Store the last answer with each selected representative -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I : Type} [Fintype I] {k q j : ℕ}
namespace Tree

def answer : Tree A → List A → Bool
  | .leaf b,_ => b
  | .test _ l _,[] => l.answer []
  | .test a l r,b::p => if a=b then r.answer p else l.answer (b::p)

theorem answer_left {a : A} {l r : Tree A} {p : List A} (h : a ∉ p) :
    (test a l r).answer p = l.answer p := by
  cases p with
  | nil => rfl
  | cons b p =>
    have n : a ≠ b := fun e => h (by simp [e])
    exact ite_eq_right n

theorem correct (T : Tree A) (S : Finset A) : T.answer (T.path S) = T.result S := by
  induction T generalizing S with
  | leaf => rfl
  | test a l r hl hr =>
    rw [path,result]
    split
    · simpa only [answer,↓reduceIte] using hr (S.erase a)
    · next h => exact (answer_left (fun m => h (marked _ _ _ m))).trans (hl S)

def bit (T : Tree A) (v : Hit A) := T.answer (v.1 ++ [v.2])

variable {M : I → Finset A} {T : Tree A}

def data (T : Tree A) (size : ∀ i, (M i).card ≤ k) (j : ℕ) (v : Point (T.events M j)) :
    Field (k-j) (Fintype.card I) :=
  let i := owner (T.events M j) v
  let m := load (T.events M j) v.val
  have cap : m ≤ Fintype.card I := card_le_univ _
  have nz : 0 < m := positive_load v
  (⟨number (M i) v.val,small_slot (owns v) (size i)⟩,⟨m-1,by omega⟩,T.bit v.val)

theorem count (size : ∀ i, (M i).card ≤ k) (v : Point (T.events M j)) :
    (T.data size j v).2.1.val+1 = load (T.events M j) v.val :=
  Nat.sub_add_cancel (positive_load v)

def record (T : Tree A) (size : ∀ i, (M i).card ≤ k) (j : ℕ) :=
  install (T.data size j)

theorem budget (size : ∀ i, (M i).card ≤ k) (d : T.depth ≤ q) (j : ℕ) :
    Allowed (T.record size j) (q.choose (j+1)) := by
  apply fits _ (count size)
  apply le_trans _ (hit_bound T d j)
  apply card_le_card
  intro u hu
  obtain ⟨i,eq⟩ := seen_iff.mp hu
  exact contains eq

end Tree


namespace Tree

variable {T U : Tree A} {M : I → Finset A} {size : ∀ i, (M i).card ≤ k}

theorem read_back (past : ∀ i, (T.path (M i)).take j = (U.path (M i)).take j)
    (h : T.record size j = U.record size j)
    (v : Point (T.events M j)) :
    load (T.events M j) v.val = load (U.events M j) v.val ∧ T.bit v.val = U.bit v.val := by
  let i := owner (T.events M j) v
  have at_i : U.record size j i = some (T.data size j v) := by rw [← h]; exact install_at v
  obtain ⟨w,hw,e⟩ := installed at_i
  have m : U.next (M i) j = some w.val := by rw [← hw]; exact owns w
  have n := congrArg (fun u => u.1.val) e
  change number (M (owner _ w)) w.val = number (M i) v.val at n
  rw [hw] at n
  have same := slot_equal (past i) (owns v) m n.symm
  have mass : (T.data size j v).2.1.val+1 = (U.data size j w).2.1.val+1 := by rw [e]
  rw [count,count,← same] at mass
  have bit : T.bit v.val = U.bit w.val := congrArg (fun u => u.2.2) e.symm
  rw [← same] at bit
  exact ⟨mass,bit⟩

theorem load_le (past : ∀ i, (T.path (M i)).take j = (U.path (M i)).take j)
    (h : T.record size j = U.record size j) (v : Hit A) :
    load (T.events M j) v ≤ load (U.events M j) v := by
  by_cases p : 0 < load (T.events M j) v
  · obtain ⟨i,hi⟩ := card_pos.mp p
    exact (read_back past h ⟨v,seen_iff.mpr ⟨i,(mem_filter.mp hi).2⟩⟩).1.le
  exact (Nat.eq_zero_of_not_pos p).le.trans (Nat.zero_le _)


def extendPath (p : List A) (h : Option (Hit A)) := h.elim p (fun v => v.1 ++ [v.2])

theorem advance (T : Tree A) (S : Finset A) (j : ℕ) :
    (T.path S).take (j+1) = extendPath ((T.path S).take j) (T.next S j) := by
  by_cases small : j < (T.path S).length
  · rw [List.take_succ_eq_append_getElem small,next,List.getElem?_eq_getElem small]
    rfl
  have top := le_of_not_gt small
  rw [List.take_of_length_le (by omega),next,List.getElem?_eq_none top,
    List.take_of_length_le top]
  rfl

theorem decode (root : T.answer [] = U.answer [])
    (records : ∀ j < k, T.record size j = U.record size j)
    (j : ℕ) (bound : j ≤ k) :
    (∀ i, (T.path (M i)).take j = (U.path (M i)).take j) ∧
    ∀ i, T.answer ((T.path (M i)).take j) = U.answer ((U.path (M i)).take j) := by
  induction j with
  | zero => simp [root]
  | succ j ih =>
    obtain ⟨past,out⟩ := ih (by omega)
    have h := records j bound
    have eq := recover past (fun v => le_antisymm (load_le past h v)
      (load_le (fun i => (past i).symm) h.symm v))
    constructor
    · intro i
      rw [advance,advance,past i,show T.next (M i) j = U.next (M i) j from congrFun eq i]
    intro i
    rw [advance,advance,show U.next (M i) j = T.next (M i) j from congrFun eq.symm i]
    cases e : T.next (M i) j with
    | none => exact out i
    | some v => exact (read_back past h ⟨v,seen_iff.mpr ⟨i,e⟩⟩).2

theorem restore (root : T.answer [] = U.answer [])
    (records : ∀ j < k, T.record size j = U.record size j) (i : I) :
    T.result (M i) = U.result (M i) := by
  have h := (decode root records k le_rfl).2 i
  rwa [List.take_of_length_le ((T.length_bound _).trans (size i)),
    List.take_of_length_le ((U.length_bound _).trans (size i)),correct,correct] at h

end Tree

end Knowing.Capacity
