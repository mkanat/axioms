import Knowing.ShatterLimit

/-! # Ordinary membership queries, repeated addresses and changes of alphabet -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {A B I : Type}

namespace Tree

/-- Ordinary membership in a fixed table. The answers never change. -/
def eval : Tree A → Finset A → Bool
  | .leaf b,_ => b
  | .test a l r,S => if a ∈ S then r.eval S else l.eval S

def remember : Tree A → Finset A → Tree A
  | .leaf b,_ => leaf b
  | .test a l r,H => if a ∈ H then r.remember H
    else test a (l.remember H) (r.remember (insert a H))

theorem remember_depth (T : Tree A) (H : Finset A) : (T.remember H).depth ≤ T.depth := by
  induction T generalizing H with
  | leaf => exact le_rfl
  | test a l r left right =>
    rw [depth,remember]
    split
    · exact (right H).trans ((le_max_right ..).trans (Nat.le_succ _))
    rw [depth]
    exact Nat.succ_le_succ (max_le_max (left H) (right _))

theorem remember_eval (T : Tree A) {H S : Finset A} (h : H ⊆ S) :
    (T.remember H).result (S \ H) = T.eval S := by
  induction T generalizing H with
  | leaf => rfl
  | test a l r left right =>
    by_cases old : a ∈ H
    · rw [remember,ite_eq_left old,eval,ite_eq_left (h old)]
      exact right h
    rw [remember,ite_eq_right old,eval,result]
    by_cases m : a ∈ S
    · have eq : (S \ H).erase a = S \ (insert a H) := by
        ext i
        simp
        tauto
      rw [ite_eq_left (mem_sdiff.mpr ⟨m,old⟩),ite_eq_left m,eq]
      exact right (insert_subset m h)
    rw [ite_eq_right (fun e => m (mem_sdiff.mp e).1),ite_eq_right m]
    exact left h

def rename (f : A → B) : Tree A → Tree B
  | .leaf b => .leaf b
  | .test a l r => .test (f a) (l.rename f) (r.rename f)

theorem depth_rename (T : Tree A) (f : A → B) : (T.rename f).depth = T.depth := by
  induction T <;> simp_all [depth,rename]

theorem eval_rename (T : Tree A) {f : A → B} {S : Finset A} {V : Finset B}
    (h : ∀ a, f a ∈ V ↔ a ∈ S) : (T.rename f).eval V = T.eval S := by
  induction T <;> simp_all [eval,rename]

end Tree

def Universal (M : I → Finset A) (q : ℕ) :=
  ∀ f : I → Bool, ∃ T : Tree A, T.depth ≤ q ∧ ∀ i, T.eval (M i) = f i

theorem upper_general [Fintype I] {M : I → Finset A} {q k : ℕ}
    (size : ∀ i, (M i).card ≤ k) (full : Universal M q) :
    Fintype.card I ≤ 2 + 28*effort q k := by
  apply upper size
  intro f
  obtain ⟨T,d,e⟩ := full f
  refine ⟨T.remember ∅,(T.remember_depth _).trans d,fun i => ?_⟩
  simpa only [sdiff_empty] using (T.remember_eval (empty_subset (M i))).trans (e i)

end Knowing.Capacity
