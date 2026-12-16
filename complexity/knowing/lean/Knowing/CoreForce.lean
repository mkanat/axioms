import Knowing.AllInputs

/-! # Forcing the value of a monotone real gate on the conditional distribution -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset
variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q K t k : ℕ} {A : Finset I} {P : I → Finset X} {C : Finset X}
    {F : (Fin k → ℝ) → ℝ} {f : Fin k → Value X}

omit [DecidableEq X] [Fintype X] [Fintype I] in
theorem combine_mono (mon : Monotone F) (good : ∀ e, thin t (f e)) :
    Monotone (combine F f) :=
  fun _ _ sub => mon (fun e => (good e).1 sub)

omit [Fintype I] in
theorem joint_value (a : Noise (D+1)) (mon : Monotone F)
    {U W : Finset X} (each : ∀ e, force a.p 1 a.eps (cut (f e) (f e W)) U) :
    force a.p 1 (k*a.eps) (cut (combine F f) (combine F f W)) U := by
  have b := rate_le a.pos.le a.one 1
  have sz : k = (univ : Finset (Fin k)).card := by simp
  unfold force miss
  conv_rhs => lhs; rw [sz]
  refine many_misses b.1 b.2.1 _ (fun e Y => ¬cut (f e) (f e W) (U ∪ Y)) ?_
    (fun e _ => each e)
  intro Y no
  by_contra! success
  exact no (mon (fun e => success e (mem_univ e)))

theorem core_value (a : Noise (D+1)) (mon : Monotone F) (good : ∀ e, thin t (f e))
    (width : t ≤ D) (ne : A.Nonempty) (big : 2 ≤ K) (enough : 2*k ≤ K*D)
    (peak : core A P (K*a.R) (D+D) C) (low : C.card ≤ D) :
    ∃ i ∈ A, hasKey a.p 1 (k*a.eps) (D+D)
      (cut (combine F f) (combine F f (P i))) (P i) := by
  have pos : 0 < K*a.R := Nat.mul_pos (by omega) a.scale
  have law := peak.conditional pos (Nat.add_le_add_right low D)
  obtain ⟨i,m,U,s,u,all⟩ := simultaneous a
    (fun e => fixed_part (good e) C) width law le_rfl big (peak.live ne) enough
  obtain ⟨mem,sub⟩ := mem_filter.mp m
  refine ⟨i,mem,C ∪ U,union_subset sub (s.trans sdiff_subset),
    (card_union_le ..).trans (Nat.add_le_add low u),joint_value a mon ?_⟩
  intro e
  refine extend_force a.pos.le a.one (all e) (fun Y h => ?_)
  change f e (C ∪ (P i \ C)) ≤ f e (C ∪ (U ∪ Y)) at h
  change f e (P i) ≤ f e (C ∪ U ∪ Y)
  rwa [union_sdiff_of_subset sub,← union_assoc] at h

theorem long_failure (a : Noise (D+1)) (mon : Monotone F) (good : ∀ e, thin t (f e))
    (width : t ≤ D) (flat : Flat P Q (D+D)) (scale : 2*(K*a.R) ≤ Q)
    (big : 2 ≤ K) (enough : 2*k ≤ K*D)
    (no : ∀ i ∈ A, ¬hasKey a.p 1 (k*a.eps) (D+D)
      (cut (combine F f) (combine F f (P i))) (P i)) :
    2^D * A.card ≤ Fintype.card I := by
  by_cases emp : A = ∅
  · simp [emp]
  obtain ⟨C,best⟩ := take_core A P (K*a.R) (D+D)
  have large : D ≤ C.card := by
    by_contra! h
    obtain ⟨i,m,hit⟩ := core_value a mon good width (ne_empty_iff_nonempty.mp emp)
      big enough best h.le
    exact no i m hit
  have law : diffuse univ P Q (D+D) := by simpa only [Flat,diffuse,part,card_univ] using flat
  have b := best.exception law (subset_univ A) (fun _ _ => Subset.rfl) scale
    (by decide) large best.1
  rwa [card_univ] at b

end Knowing.Packing.Local
