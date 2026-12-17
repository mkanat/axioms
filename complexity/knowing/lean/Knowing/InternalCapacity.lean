import Knowing.LabelsAtNodes

/-! # How many labels the internal nodes can store -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {q k n m b d r : ℕ}

theorem expand (left : Supports q n m) (right : Supports q d b)
    (fit : n ≤ k) (ok : d + 2^r ≤ k) : Supports (q+1) k (r+(m+b)) := by
  obtain ⟨A,I,_,M,s,p,t⟩ := left
  obtain ⟨B,J,_,N,u,e,g⟩ := right
  exact ⟨_,_,inferInstance,combine r M N,by simp [s,u],
    combine_size (fun i => (p i).trans fit) e ok,combine_read t g r⟩

def costs (f : ℕ → ℕ → ℕ) : ℕ → ℕ → ℕ
  | 0,_ => 0
  | _+1,0 => 0
  | a+1,c+1 => f (a+1) c + (costs f a (c+1) + costs f a c)

theorem internal (q k : ℕ) : Supports q (room q k) (costs gain q k) := by
  induction q generalizing k with
  | zero => exact vacant _ _
  | succ q ih =>
    cases k with
    | zero => exact vacant _ _
    | succ k =>
      rw [costs]
      exact expand (ih _) (ih _) (room_left ..) (room_right ..)

theorem cost_eq (q k : ℕ) : costs (fun _ c => bits (c+1)) q k = effort q k := by
  induction q generalizing k with
  | zero => simp [costs,effort]
  | succ q ih =>
    cases k with
    | zero => simp [costs,effort]
    | succ k =>
      have h := pascal q k
      rw [split_target,split_target,split_target] at h
      rw [costs,ih,ih]
      omega

theorem actual (q k : ℕ) : Attain q k (costs gain q k) := by
  obtain ⟨A,I,_,M,n,s,p⟩ := internal q k
  refine ⟨_,_,inferInstance,M,n,fun i => (s i).trans (Nat.sub_le ..),fun f => ?_⟩
  obtain ⟨T,d,_,e⟩ := p false f
  exact ⟨T,d,e⟩

theorem additive (q k : ℕ) :
    effort q k ≤ costs gain q k + costs (fun h _ => 2*h+1) q k := by
  rw [← cost_eq]
  induction q generalizing k with
  | zero => simp [costs]
  | succ q ih =>
    cases k with
    | zero => simp [costs]
    | succ k =>
      rw [costs,costs,costs]
      have localBound := loss (show 0 < q+1 by omega) k
      have l := ih (k+1)
      have r := ih k
      omega

end Knowing.Capacity
