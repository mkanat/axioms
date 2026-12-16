import Knowing.FlatSamples

/-! # Checking the same relation at rotated, masked inputs -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {J N : Type} {V : Test N} {k u : ℕ} {σ : Equiv.Perm N}
    {a : J → Equiv.Perm N}

/-- τ σ = σ τ permits rotating a trial before submitting it. -/
def Compatible (σ : Equiv.Perm N) (a : J → Equiv.Perm N) :=
  ∀ j x, move σ (move (a j) x) = move (a j) (move σ x)

def run (a : Equiv.Perm N) (b x : N → Bool) := move a (toggle b x)

def trials [Fintype J] [Fintype N] (V : Test N) (σ : Equiv.Perm N)
    (a : J → Equiv.Perm N) (b : J → N → Bool) (u : ℕ) : Test N :=
  fun x y => ∃ w : J → N → Bool, Flat w y u ∧
    ∀ j, V (run (a j) (b j) x) (run (a j) (move σ (b j)) (w j))

private theorem commute (c : Compatible σ a) (j : J) (b x) :
    move σ (run (a j) b x) = run (a j) (move σ b) (move σ x) := c j _

variable [Fintype J] [Fintype N]

theorem trials_sound [Nonempty J] (c : Compatible σ a) (sound : Sound V σ k)
    (half : 2*(k+u) < Fintype.card N) (b : J → N → Bool) :
    Sound (trials V σ a b u) σ (k+u) := by
  rintro x y ⟨w,h,ok⟩
  apply flat_sound half _ h
  intro j
  have d := sound _ _ (ok j)
  rw [commute c] at d
  rwa [run,run,same_distance] at d

/-- Choose the input masks so the prescribed inputs are seen. -/
def setting (a : J → Equiv.Perm N) (X : J → N → Bool) (z : N → Bool) (j : J) :=
  toggle (move (a j).symm (X j)) z

omit [Fintype J] [Fintype N] in
theorem recover (X : J → N → Bool) (z) (j) :
    run (a j) (setting a X z j) z = X j := by
  funext i
  simp [run,move,toggle,setting]

omit [Fintype J] [Fintype N] in
theorem trial_loss (X Y : J → N → Bool) (z : N → Bool)
    (c : Compatible σ a) (i : N) (j : J) :
    miss (setting a Y (move σ (setting a X z j)) j) (move σ z) i =
    miss (move σ (X j)) (Y j) (a j i) := by
  let b := move σ (setting a X z j)
  have truth : run (a j) b (move σ z) = move σ (X j) := by
    unfold b
    rw [← commute c, recover]
  rw [← truth]
  unfold miss
  change (if xor (Y j (a j i)) (b i) = move σ z i then 0 else 1 : ℝ) =
    if move (a j) (toggle b (move σ z)) (a j i) = Y j (a j i) then 0 else 1
  rw [show move (a j) (toggle b (move σ z)) (a j i) = toggle b (move σ z) i by
    simp [move],toggle]
  generalize Y j (a j i) = v
  generalize move σ z i = r
  generalize b i = t
  cases v <;> cases t <;> cases r <;> rfl


theorem trials_yes [Nonempty N] (X Y : J → N → Bool) (z : N → Bool)
    (c : Compatible σ a) (ok : ∀ j, V (X j) (Y j)) (sound : Sound V σ k)
    (half : 2*(k+u) < Fintype.card N)
    (balance : ∑ i, |(∑ j, miss (move σ (X j)) (Y j) (a j i)) -
      ∑ j, rate (move σ (X j)) (Y j)| ≤ (Fintype.card J : ℝ) * u) :
    z ∈ diagonal (trials V σ a (setting a X z) u) σ := by
  let b j := move σ (setting a X z j)
  let w j := setting a Y (b j) j
  have back j : run (a j) (b j) (w j) = Y j := by
    unfold w run setting
    funext i
    simp [move,toggle]
    cases b j ((a j).symm i) <;> cases Y j i <;> rfl
  refine mem_filter.mpr ⟨mem_univ _,w,?_,?_⟩
  · refine ⟨∑ j, rate (move σ (X j)) (Y j),sum_nonneg (fun _ _ => by unfold rate; positivity),?_,?_⟩
    · rw [mul_sum]
      have pn : 0 < (Fintype.card N : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
      calc
        _ ≤ ∑ _j : J, (1 : ℝ) := by
          apply sum_le_sum
          intro j _
          rw [rate,← mul_div_assoc,div_le_iff₀ pn,one_mul]
          have p := sound _ _ (ok j)
          exact_mod_cast (show 2*mismatch (move σ (X j)) (Y j) ≤ Fintype.card N by omega)
        _ = _ := by simp
    · simpa only [losses,w,b,trial_loss X Y z c] using balance
  · intro j
    rw [recover]
    change V (X j) (run (a j) (b j) (w j))
    rw [back]
    exact ok j

end Knowing.Routing
