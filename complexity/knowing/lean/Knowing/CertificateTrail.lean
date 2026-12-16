import Knowing.Certificates

/-!
# Replaying a history of applications

A run using a list of packets is successful only when every transition
accepted its packet. The existence proof may choose the next packet after
seeing the state. Record each such choice and replay the same history.
-/

noncomputable section
namespace Knowing.Fast
open Blocks
open scoped Classical

structure Trail (n : ℕ) (T : ℕ → Type) where
  start : T 0
  move : ∀ j : Fin n, T j.val → Word → T (j.val+1)
  check : ∀ j : Fin n, T j.val → Word → Bool

namespace Trail
variable {n : ℕ} {T : ℕ → Type} [∀ j, Nonempty (T j)]
  (M : Trail n T) (plan : ∀ j : Fin n, T j.val → Word)

def record : ∀ k, T k × Bool
  | 0 => (M.start,true)
  | k+1 =>
    if h : k < n then
      let x := record k
      let w := plan ⟨k,h⟩ x.1
      (M.move ⟨k,h⟩ x.1 w,x.2 && M.check ⟨k,h⟩ x.1 w)
    else (Classical.arbitrary _,false)

theorem step (j : Fin n) :
    M.record plan (j.val+1) =
      let x := M.record plan j.val
      let w := plan j x.1
      (M.move j x.1 w,x.2 && M.check j x.1 w) := by
  rw [record,dite_eq_left j.isLt]

theorem sound (R : ∀ j, T j → Prop) (init : R 0 M.start)
    (keep : ∀ j x w, M.check j x w = true → R j.val x → R (j.val+1) (M.move j x w)) :
    ∀ k, k ≤ n → (M.record plan k).2 = true → R k (M.record plan k).1 := by
  intro k le
  induction k with
  | zero => simpa only [record] using fun _ : True => init
  | succ k ih =>
    rw [M.step plan ⟨k,le⟩]
    intro h
    obtain ⟨a,b⟩ := Bool.and_eq_true _ _ |>.mp h
    exact keep _ _ _ b (ih (by omega) a)

def replay (v : Fin n → Word) := M.record (fun j _ => v j) n

theorem recorded :
    M.replay (fun j => plan j (M.record plan j.val).1) = M.record plan n := by
  let W := fun j : Fin n => plan j (M.record plan j.val).1
  have same (k : ℕ) (le : k ≤ n) :
      M.record (fun j _ => W j) k = M.record plan k := by
    induction k with
    | zero => rfl
    | succ k ih =>
      rw [M.step _ ⟨k,le⟩,M.step plan ⟨k,le⟩]
      simp only [ih (by omega),W]
  exact same n le_rfl

theorem complete (P : ∀ j, T j → Prop) (init : P 0 M.start)
    (keep : ∀ j x w, M.check j x w = true → P j.val x → P (j.val+1) (M.move j x w))
    {cert : Bool} {b : ℕ}
    (supply : ∀ j x, P j.val x → ∃ w, Budget cert b w ∧ M.check j x w = true) :
    ∃ v : Fin n → Word, (∀ j, Budget cert b (v j)) ∧ (M.replay v).2 = true := by
  let next := fun j x => if h : P j.val x then (supply j x h).choose else []
  have good (j : Fin n) (x : T j.val) (h : P j.val x) :
      Budget cert b (next j x) ∧ M.check j x (next j x) = true := by
    rw [show next j x = _ from dite_eq_left h]
    exact (supply j x h).choose_spec
  have all (k : ℕ) (le : k ≤ n) :
      P k (M.record next k).1 ∧ (M.record next k).2 = true := by
    induction k with
    | zero => exact ⟨init,rfl⟩
    | succ k ih =>
      obtain ⟨state,prev⟩ := ih (by omega)
      have valid := (good ⟨k,le⟩ _ state).2
      rw [M.step next ⟨k,le⟩]
      exact ⟨keep _ _ _ valid state,(Bool.and_eq_true _ _).mpr ⟨prev,valid⟩⟩
  refine ⟨_,fun j => (good j _ (all _ j.isLt.le).1).1,?_⟩
  rw [recorded]
  exact (all n le_rfl).2

end Trail
end Knowing.Fast
