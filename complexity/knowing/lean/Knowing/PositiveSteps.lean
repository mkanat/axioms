import Knowing.FirstCounts

/-! # Positive answers and their priorities in a binary decision tree -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

/-- A yes consumes its address. A usual tree can keep the earlier
positive answers in its control state instead of asking again. -/
inductive Tree (A : Type) where
  | leaf : Bool → Tree A
  | test : A → Tree A → Tree A → Tree A

variable {A : Type}
abbrev Hit (A : Type) := List A × A

namespace Tree

def depth : Tree A → ℕ
  | .leaf _ => 0
  | .test _ l r => max l.depth r.depth + 1

def path : Tree A → Finset A → List A
  | .leaf _,_ => []
  | .test a l r,S => if a ∈ S then a :: r.path (S.erase a) else l.path S

def result : Tree A → Finset A → Bool
  | .leaf b,_ => b
  | .test a l r,S => if a ∈ S then r.result (S.erase a) else l.result S

def next (T : Tree A) (S : Finset A) (j : ℕ) : Option (Hit A) :=
  (T.path S)[j]?.map fun a => ((T.path S).take j,a)

def score : Tree A → List A → A → ℕ
  | .leaf _,_,_ => 0
  | .test a l r,[],b => if a=b then max l.depth r.depth + 1 else l.score [] b
  | .test a l r,c::p,b => if a=c then r.score p b else l.score (c::p) b

def rank (T : Tree A) (v : Hit A) := T.score v.1 v.2

variable {T : Tree A} {S : Finset A} {a b : A} {j : ℕ} {v : Hit A}

theorem score_le (T : Tree A) (b : A) : T.score [] b ≤ T.depth := by
  induction T with
  | leaf => exact le_rfl
  | test a l r ih _ =>
    simp only [score,depth]
    split <;> omega

theorem marked (T : Tree A) (S : Finset A) : ∀ b ∈ T.path S, b ∈ S := by
  induction T generalizing S with
  | leaf => simp [path]
  | test a l r hl hr =>
    rw [path]
    split
    · intro b m
      rcases List.mem_cons.mp m with rfl|m
      · assumption
      exact mem_of_mem_erase (hr _ _ m)
    exact hl _

theorem fresh (T : Tree A) (S : Finset A) : (T.path S).Nodup := by
  induction T generalizing S with
  | leaf => simp [path]
  | test a l r hl hr =>
    rw [path]
    split
    · exact List.nodup_cons.mpr ⟨fun m => (mem_erase.mp (marked r _ a m)).1 rfl,hr _⟩
    exact hl _

theorem priority (T : Tree A) (S : Finset A) (j : ℕ) (b : A)
    (yes : b ∈ S) (unused : b ∉ (T.path S).take j)
    (pos : 0 < T.score ((T.path S).take j) b) :
    ∃ a, (T.path S)[j]? = some a ∧
      (a=b ∨ T.score ((T.path S).take j) b < T.score ((T.path S).take j) a) := by
  induction T generalizing S j with
  | leaf => simp [score] at pos
  | test c l r hl hr =>
    by_cases hit : c ∈ S
    · cases j with
      | zero =>
        refine ⟨c,by simp [path,hit],?_⟩
        by_cases same : c=b
        · exact .inl same
        simp only [List.take_zero,score,ite_eq_right same]
        exact .inr ((l.score_le b).trans_lt (Nat.lt_succ_of_le (le_max_left ..)))
      | succ i =>
        simp only [path,ite_eq_left hit,List.take_succ_cons,List.mem_cons,not_or,
          score,List.getElem?_cons_succ] at unused pos ⊢
        exact hr _ i (mem_erase.mpr ⟨unused.1,yes⟩) unused.2 pos
    have first (u : A) (hu : u ∈ S) :
        (test c l r).score ((l.path S).take j) u = l.score ((l.path S).take j) u := by
      cases e : (l.path S).take j with
      | nil => exact ite_eq_right (by rintro rfl; contradiction)
      | cons d p =>
        have m : d ∈ S := marked l S _ (List.mem_of_mem_take (by rw [e]; simp))
        exact ite_eq_right (by rintro rfl; contradiction)
    simp only [path,ite_eq_right hit,first b yes] at pos unused ⊢
    obtain ⟨a,m,ok⟩ := hl _ j yes unused pos
    exact ⟨a,m,by rwa [first a (marked _ _ _ (List.mem_of_getElem? m))]⟩

end Tree

end Knowing.Capacity
