import RelationalCrypto.Observer.SeedIntersection
import RelationalCrypto.Models.SwingInspections

/-! The two seed-circle intersections, their complete Axiom 5 extension,
and the work performed by two procedures starting from the same seed. -/

namespace RelationalCrypto.SeedIntersection
open RelationalSpace Intersections EvaluationCost

private def seedPos : Seed → Pair ℝ
  | none => (0, 1)
  | some none => (1, 0)
  | some (some ()) => (0, 0)

private def extendedPos : Option Seed → Pair ℝ
  | none => (1, -1)
  | some p => seedPos p

private theorem seed_position (p : Seed) : Frame.seed.pos p = seedPos p := by
  have value (p : Seed) (u v : ℚ) (h : RatioPlane.Stage.coords RatioPlane.equilateralSeed p = (u,v)) :
      Frame.seed.pos p = ((u : ℝ), (v : ℝ)) := by
    change ((↑(RatioPlane.Stage.coords RatioPlane.equilateralSeed p).1 : ℝ),
      (↑(RatioPlane.Stage.coords RatioPlane.equilateralSeed p).2 : ℝ)) = _
    rw [h]
  rcases p with _ | (_ | ⟨⟩)
  · simpa [seedPos] using value none 0 1 (by decide +kernel)
  · simpa [seedPos] using value (some none) 1 0 (by decide +kernel)
  · simpa [seedPos] using value (some (some ())) 0 0 (by decide +kernel)

private def squared : Rank → ℝ | .self => 0 | .side => 1 | .across => 3

private theorem rank_distance (a b : Option Seed) :
    squared (rank (a,b)) = distanceSq (extendedPos a) (extendedPos b) := by
  rcases a with _ | (_ | (_ | ⟨⟩)) <;> rcases b with _ | (_ | (_ | ⟨⟩)) <;>
    norm_num [squared, rank, tip, extendedPos, seedPos, distanceSq, form, diff]

private theorem below_iff (a b : Rank) : a.below b = true ↔ squared a < squared b := by
  cases a <;> cases b <;> norm_num [Rank.below, squared]

theorem preserves_seed : extended.PreservesRanking
    (comparison Frame.seed.interp Frame.seed.catalog Frame.seed.unique) some := by
  intro a b c d
  change (rank (some a, some b)).below (rank (some c, some d)) = true ↔ less _ _ _ _ = true
  rw [below_iff, rank_distance, rank_distance, less_iff Frame.seed.interp]
  change _ ↔ distanceSq (Frame.seed.pos a) (Frame.seed.pos b) < distanceSq (Frame.seed.pos c) (Frame.seed.pos d)
  rw [seed_position a, seed_position b, seed_position c, seed_position d]
  rfl

/-- Verification in the oblique frame of the actual equilateral seed. -/
theorem both_intersections (z : Pair ℝ) :
    z ∈ direct.1.map extendedPos ↔
      distanceSq z (Frame.seed.pos origin) = distanceSq (Frame.seed.pos origin) (Frame.seed.pos base) ∧
      distanceSq z (Frame.seed.pos base) = distanceSq (Frame.seed.pos origin) (Frame.seed.pos base) := by
  obtain ⟨u,v⟩ := z
  simp only [seed_position]
  simp [direct, extendedPos, seedPos, tip, origin, base, distanceSq, form, diff, Prod.ext_iff]
  constructor
  · rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) <;> norm_num
  · rintro ⟨h, k⟩
    have line : 2*u+v = 1 := by linarith only [h, k]
    have sq : v^2 = 1 := by nlinarith only [h, congrArg (fun x : ℝ => x^2) line]
    rcases sq_eq_one_iff.mp sq with pos | neg
    · exact Or.inl ⟨by linarith, pos⟩
    · exact Or.inr ⟨by linarith, neg⟩

/-- The full scan asks five actual equality questions. The direct construction
returns the same old and fresh creations without asking for a difference. -/
theorem seed_work :
    let C := comparison Frame.seed.interp Frame.seed.catalog Frame.seed.unique
    (withScan C).1 = direct.1 ∧ ((withScan C).2.map Prod.fst) = List.replicate 5 .equal ∧
      direct.2 = [] := by
  exact ⟨rfl, rfl, rfl⟩

end RelationalCrypto.SeedIntersection
