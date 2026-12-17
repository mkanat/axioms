import Knowing.ExactVotes

/-! # Removing auxiliary answers by checking local consistency -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {X : Type} {t r n : ℕ} {f : X → Bool} {B : Lists X t}

/-- Read an address using only the offered contexts and the list procedure. -/
def answer (B : Lists X t) (H : List (Context X t)) (x : X) :=
  decide (H.length < 2 * (H.filter (fun a => vote B a x)).length)

theorem wins {H : List (Context X t)} {x : X}
    (few : 2 * losses f B H x < H.length) : answer B H x = f x := by
  have count : losses f B H x =
      (if f x then H.length - (H.filter fun a => vote B a x).length
       else (H.filter fun a => vote B a x).length) := by
    clear few
    induction H with
    | nil => simp [losses]
    | cons a H ih =>
      have size := List.length_filter_le (fun a => vote B a x) H
      have h : losses f B (a::H) x = miss f B a x + losses f B H x := by simp [losses]
      rw [h,ih]
      cases ans : f x <;> cases guess : vote B a x <;>
        simp [miss,ans,guess] <;> omega
  rw [count] at few
  unfold answer
  cases e : f x <;> simp [e] at few ⊢ <;> omega

/-- Each value is specified by earlier entries. This includes the bits
of a deterministic space-time table with a supplied initial word. -/
structure Rule (X : Type) where
  time : X → ℕ
  step : X → (X → Bool) → Bool
  reads : ∀ x u v, (∀ y, time y < time x → u y = v y) → step x u = step x v

def Valid (R : Rule X) (g : X → Bool) := ∀ x, g x = R.step x g

theorem unique {R : Rule X} {g : X → Bool} (h : Valid R f) (q : Valid R g) : g = f := by
  have early (m : ℕ) (x : X) (low : R.time x < m) : g x = f x := by
    induction m generalizing x with
    | zero => omega
    | succ m ih =>
      exact (q x).trans ((R.reads x _ _ fun y lt => ih y (by omega)).trans (h x).symm)
  exact funext fun x => early (R.time x + 1) x (by omega)

/-- Soundness holds even for bad list routines. Completeness needs a
single good one, so the guessed data can include a choice of coins. -/
theorem checked_table [Fintype X] [Nonempty X] {Z : Type} {R : Rule X}
    (init : Valid R f) (domain : Fintype.card X ≤ 2^n) (len : 0 < t) (slack : 8*r ≤ t)
    (give : Z → Lists X t) (good : ∃ z, ∀ p, f ∘ p ∈ give z p ∧ (give z p).card ≤ 2^r)
    (x : X) (b : Bool) :
    f x = b ↔ ∃ (z : Z) (H : List (Context X t)), H.length = 4*(n+1) ∧
      Valid R (answer (give z) H) ∧ answer (give z) H x = b := by
  constructor
  · intro hit
    obtain ⟨z,h⟩ := good
    obtain ⟨H,length,all⟩ := advice domain len slack (fun p => (h p).1) (fun p => (h p).2)
    have eq : answer (give z) H = f := funext fun v => wins (all v)
    exact ⟨z,H,length,eq.symm ▸ init,(congrFun eq x).trans hit⟩
  · rintro ⟨z,H,_,ok,out⟩
    exact (congrFun (unique init ok) x).symm.trans out

end Knowing.ProofCode
