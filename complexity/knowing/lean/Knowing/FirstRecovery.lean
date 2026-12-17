import Knowing.PositiveSteps

/-! # Recover all choices of a positive address from their multiplicities -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A I : Type}

namespace Tree

variable {T : Tree A} {S : Finset A} {j : ℕ} {v : Hit A}

theorem at_next (yes : T.next S j = some v) :
    v.1 = (T.path S).take j ∧ v.1.length = j ∧ v.2 ∈ S ∧ v.2 ∉ v.1 := by
  obtain ⟨a,e,rfl⟩ := Option.map_eq_some_iff.mp yes
  obtain ⟨lt,rfl⟩ := List.getElem?_eq_some_iff.mp e
  refine ⟨rfl,by simp [Nat.min_eq_left lt.le],marked _ _ _ (List.getElem_mem _),?_⟩
  have fresh : ((T.path S).take (j+1)).Nodup := (T.fresh S).take
  rw [List.take_succ_eq_append_getElem lt,List.nodup_append] at fresh
  exact fun m => fresh.2.2 _ m _ (List.mem_singleton_self _) rfl

theorem eligible (T : Tree A) (S : Finset A) (j : ℕ) (a : A) (get : (T.path S)[j]? = some a) :
    0 < T.score ((T.path S).take j) a := by
  induction T generalizing S j with
  | leaf => simp [path] at get
  | test c l r hl hr =>
    by_cases hit : c ∈ S
    · cases j with
      | zero =>
        simp [path,hit] at get
        simp [score,get]
      | succ i =>
        simp only [path,ite_eq_left hit,List.take_succ_cons,score,
          List.getElem?_cons_succ] at get ⊢
        exact hr _ i get
    have ne : c ≠ a := fun same => hit
      (same.symm ▸ marked _ _ _ (List.mem_of_getElem? get))
    simp only [path,ite_eq_right hit] at get ⊢
    have pos := hl _ j get
    cases h : (l.path S).take j with
    | nil => simpa [score,ne,← h] using pos
    | cons b p =>
      have mb : b ∈ S := marked l S _ (List.mem_of_mem_take (by rw [h]; simp))
      have diff : c ≠ b := by rintro rfl; contradiction
      rw [h] at pos
      simpa [score,diff] using pos

theorem positive (yes : T.next S j = some v) : 0 < T.rank v := by
  obtain ⟨a,e,rfl⟩ := Option.map_eq_some_iff.mp yes
  exact eligible _ _ _ _ e

def events (T : Tree A) (M : I → Finset A) (j : ℕ) := fun i => T.next (M i) j

variable [Fintype I] {U : Tree A} {M : I → Finset A}

theorem recover (past : ∀ i, (T.path (M i)).take j = (U.path (M i)).take j)
    (counts : ∀ u, load (T.events M j) u = load (U.events M j) u) :
    T.events M j = U.events M j := by
  apply from_counts (r:=T.rank) counts
  intro i
  cases g : U.events M j i with
  | none =>
    cases e : T.events M j i with
    | none => exact .inl rfl
    | some z => exact .inr (positive e)
  | some z =>
    have good : 0 < T.rank z := by
      have live : 0 < load (T.events M j) z := by
        rw [counts]
        exact card_pos.mpr ⟨i,mem_filter.mpr ⟨mem_univ _,g⟩⟩
      obtain ⟨y,hy⟩ := card_pos.mp live
      exact positive (mem_filter.mp hy).2
    obtain ⟨old,_,m,diff⟩ := at_next g
    have same := old.trans (past i).symm
    unfold rank at good
    rw [same] at good diff
    obtain ⟨a,e,ok⟩ := T.priority (M i) j z.2 m diff good
    simp only [events,next,e,Option.map_some,value,Option.elim,rank]
    rcases ok with eq|lt
    · exact .inl (congrArg some (Prod.ext same.symm eq))
    exact .inr (by rwa [same])

end Tree

end Knowing.Capacity
