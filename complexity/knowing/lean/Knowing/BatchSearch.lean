import Knowing.ProbeRank

/-! # Locating a transition with fixed batches of questions -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {I A : Type} {S : Finset I} {M : I → Finset A} {r : I → ℕ}
    {f : I → Prop} {p d a : ℕ}

/-- The p boundaries separate p + 1 intervals, each containing d + 1 integers. -/
theorem localize (within : ∀ i ∈ S, a ≤ r i ∧ r i ≤ a + p*(d+1)+d)
    (shared : ∀ j < p, ∀ x ∈ S, ∀ y ∈ S,
      r x ≤ a + j*(d+1)+d ↔ r y ≤ a + j*(d+1)+d) :
    ∃ c, ∀ i ∈ S, c ≤ r i ∧ r i ≤ c+d := by
  induction p with
  | zero => exact ⟨a,by simpa using within⟩
  | succ p ih =>
    by_cases low : ∃ i ∈ S, r i ≤ a + p*(d+1)+d
    · obtain ⟨i,hi,le⟩ := low
      exact ih (fun y hy => ⟨(within y hy).1,(shared p (by omega) i hi y hy).mp le⟩)
        (fun j hj => shared j (by omega))
    push Not at low
    refine ⟨a+p*(d+1)+d+1,fun i hi => ?_⟩
    have h := within i hi
    have l := low i hi
    rw [Nat.succ_mul] at h
    omega

theorem batch_search (ps : List ℕ) (query : ℕ → A)
    (within : ∀ i ∈ S, a ≤ r i ∧ r i ≤ a+score ps)
    (reply : ∀ i ∈ S, ∀ j < a+score ps, query j ∈ M i ↔ r i ≤ j)
    (enough : ∀ x ∈ S, ∀ y ∈ S, r x = r y → (f x ↔ f y)) :
    reads M f ps S := by
  induction ps generalizing S a with
  | nil =>
    intro x hx y hy
    apply enough x hx y hy
    have h := within x hx
    have g := within y hy
    rw [score] at h g
    omega
  | cons p ps ih =>
    let d := score ps
    let boundary (j : ℕ) := a+j*(d+1)+d
    let U := (range p).image fun j => query (boundary j)
    have limit (j) (lt : j < p) : boundary j < a+score (p::ps) := by
      have h := Nat.mul_lt_mul_of_pos_right lt (show 0 < d+1 by omega)
      change a+j*(d+1)+d < a+(p*(d+1)+d)
      omega
    refine ⟨U,card_image_le.trans (by simp),fun T sub fixed => ?_⟩
    have shared (j) (lt : j < p) (x) (hx : x ∈ T) (y) (hy : y ∈ T) :
        r x ≤ boundary j ↔ r y ≤ boundary j := by
      rw [← reply x (sub hx) _ (limit j lt),← reply y (sub hy) _ (limit j lt)]
      exact fixed _ (mem_image_of_mem _ (mem_range.mpr lt)) x hx y hy
    obtain ⟨c,small⟩ := localize (a:=a) (d:=d) (r:=r) (S:=T)
      (fun i hi => by simpa only [score,add_assoc,d] using within i (sub hi)) shared
    by_cases big : a+score (p::ps) < c+d
    · refine ih (a:=a+score (p::ps)-d) (S:=T) ?_ ?_ (fun x hx y hy => enough x (sub hx) y (sub hy))
      · intro i hi
        have h := within i (sub hi)
        have g := small i hi
        change _ ≤ _ ∧ _ ≤ _+d
        omega
      intro i hi j hj
      apply reply i (sub hi) j
      change _ < _+d at hj
      have h : d ≤ score (p::ps) := Nat.le_add_left _ _
      omega
    exact ih small (fun i hi j hj => reply i (sub hi) j (hj.trans_le (le_of_not_gt big)))
      (fun x hx y hy => enough x (sub hx) y (sub hy))

end Knowing.Comparison
