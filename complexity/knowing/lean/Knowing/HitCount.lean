import Knowing.FirstRecovery

/-! # Counting the nodes at each number of positive answers -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A : Type}
namespace Tree

def hits : Tree A → ℕ → Finset (Hit A)
  | .leaf _,_ => ∅
  | .test a l _,0 => insert ([],a) (l.hits 0)
  | .test a l r,j+1 => l.hits (j+1) ∪ (r.hits j).image (fun u => (a::u.1,u.2))

theorem hit_bound {q : ℕ} (T : Tree A) (d : T.depth ≤ q) (j : ℕ) :
    (T.hits j).card ≤ q.choose (j+1) := by
  induction T generalizing q j with
  | leaf => simp [hits]
  | test a l r hl hr =>
    cases q with
    | zero => simp [depth] at d
    | succ q =>
      obtain ⟨left,right⟩ := max_le_iff.mp (Nat.succ_le_succ_iff.mp d)
      cases j with
      | zero =>
        rw [hits]
        apply (card_insert_le ..).trans
        simpa using Nat.add_le_add_right (hl left 0) 1
      | succ j =>
        rw [hits,Nat.choose_succ_succ',add_comm (q.choose (j+1))]
        exact (card_union_le ..).trans
          (Nat.add_le_add (hl left _) (card_image_le.trans (hr right _)))

theorem contains {S : Finset A} {v : Hit A} {j : ℕ} {T : Tree A}
    (yes : T.next S j = some v) : v ∈ T.hits j := by
  induction T generalizing v j S with
  | leaf => simp [next,path] at yes
  | test a l r hl hr =>
    by_cases h : a ∈ S
    · cases j with
      | zero =>
        simp [next,path,h] at yes
        rw [← yes,hits]
        exact mem_insert_self ..
      | succ j =>
        rw [hits]
        apply mem_union_right
        simp only [next,path,ite_eq_left h,List.take_succ_cons,List.getElem?_cons_succ] at yes
        obtain ⟨b,e,rfl⟩ := Option.map_eq_some_iff.mp yes
        exact mem_image.mpr ⟨_,hr (S:=S.erase a) (v:=((r.path (S.erase a)).take j,b)) (j:=j)
          (by simp [next,e]),rfl⟩
    have m := hl (S:=S) (j:=j) (v:=v) (by simpa [next,path,h] using yes)
    cases j with
    | zero => exact mem_insert_of_mem m
    | succ => exact mem_union_left _ m

end Tree

end Knowing.Capacity
