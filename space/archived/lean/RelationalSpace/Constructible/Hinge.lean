import RelationalSpace.Constructible.RationalPlane
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-! A fixed pivot, a reference tip and a moving tip in the rational frame of space §4.2. We use the
comparison law on pairs of signed ratios from `RatioPlane`. All point formulas describe
positions the observer can posit on demand. -/

namespace RelationalSpace.Hinge

open RatioPlane

/-- One directed step about the pivot. The previous equilateral construction gives it. -/
abbrev forward := RatioPlane.third

def backward (c p : Point) : Point :=
  let u := p.1 - c.1
  let v := p.2 - c.2
  (c.1 + u + v, c.2 - u)

/-- Each step preserves the arm's difference from the pivot and has the same tip-to-tip
difference as the arm. -/
theorem step (c p : Point) :
    comparison.Congruent (c, forward c p) (c,p) ∧
    comparison.Congruent (p, forward c p) (c,p) := third_equidistant c p

theorem reverse_step (c p : Point) :
    backward c (forward c p) = p ∧ forward c (backward c p) = p := by
  constructor <;> apply Prod.ext <;> dsimp [backward, forward, third] <;> ring

theorem six_steps (c p : Point) : (forward c)^[6] p = p := by
  apply Prod.ext <;> dsimp [Function.iterate_succ_apply, forward, third] <;> ring

/-- Both directions from a nonzero arm have exactly the same two specified differences. -/
theorem two_directions {c p : Point} (h : c ≠ p) :
    forward c p ≠ backward c p ∧
    comparison.Congruent (c, forward c p) (c, backward c p) ∧
    comparison.Congruent (p, forward c p) (p, backward c p) := by
  constructor
  · intro he
    have hx := congrArg Prod.fst he
    have hy := congrArg Prod.snd he
    dsimp [forward, third, backward] at hx hy
    apply h
    exact Prod.ext (by linarith only [hx,hy]) (by linarith only [hx,hy])
  · constructor <;> apply congruent_iff.mpr <;> dsimp [forward, third, backward, separation, normSq] <;> ring

/-- The unit hinge has a pivot at (0,0) and a fixed reference tip at (1,0).
The two coordinates below use the ratio plane's equilateral basis. -/
def pivot : Point := (0,0)
def reference : Point := (1,0)

/-- Reflection fixing the pivot and the reference tip in the equilateral basis. -/
def mirror (p : Point) : Point := (p.1 + p.2, -p.2)

/-- Once radius and reference chord are both specified, all solutions form one mirror pair.
On the reference diameter the two coincide. -/
theorem same_two_differences (p q : Point) :
    (comparison.Congruent (pivot,q) (pivot,p) ∧
     comparison.Congruent (reference,q) (reference,p)) ↔ q = p ∨ q = mirror p := by
  obtain ⟨x,y⟩ := p
  obtain ⟨u,v⟩ := q
  simp only [congruent_iff]
  constructor
  · rintro ⟨hr, hc⟩
    dsimp [pivot, reference, separation, normSq] at hr hc
    have axis : 2*u + v = 2*x + y := by linarith only [hr, hc]
    have factor : (v-y) * (v+y) = 0 := by
      nlinarith only [hr, congrArg (fun w : ℚ => w^2) axis]
    rcases mul_eq_zero.mp factor with h | h
    · exact Or.inl (Prod.ext (by linarith only [axis, h]) (by linarith only [h]))
    · apply Or.inr
      apply Prod.ext <;> dsimp [mirror] <;> linarith only [axis,h]
  · rintro (h | h) <;> cases h
    · exact ⟨rfl,rfl⟩
    · constructor <;> dsimp [pivot, reference, mirror, separation, normSq] <;> ring

/-- A single off-axis reference distinguishes the two sides by an ordinal comparison. -/
theorem marker_selects_side (p : Point) :
    comparison.lt ((0,1), p) ((0,1), mirror p) ↔ 0 < p.2 := by
  obtain ⟨x,y⟩ := p
  change separation ((0,1),(x,y)) < separation ((0,1),mirror (x,y)) ↔ 0 < y
  dsimp [separation, normSq, mirror]
  constructor <;> intro h <;> linarith only [h]

def tip (t : ℚ) : Point :=
  let d := 1 + 3*t^2
  ((1-3*t^2-2*t)/d, 4*t/d)

theorem starts_at_reference : tip 0 = reference := by norm_num [tip, reference]

theorem fixed_arm (t : ℚ) : comparison.Congruent (pivot, tip t) (pivot, reference) := by
  apply congruent_iff.mpr
  have hd : 0 < 1 + 3*t^2 := by positivity
  dsimp [pivot, reference, tip, separation, normSq]
  field_simp [hd.ne']
  ring

private theorem chord_formula (t : ℚ) : separation (reference, tip t) = 12*t^2/(1+3*t^2) := by
  have hd : 0 < 1 + 3*t^2 := by positivity
  dsimp [reference, tip, separation, normSq]
  field_simp [hd.ne']
  ring

/-- On the outward half of the sweep the third difference strictly increases. -/
theorem chord_increases {s t : ℚ} (hs : 0 ≤ s) (hst : s < t) :
    comparison.lt (reference, tip s) (reference, tip t) := by
  change separation _ < separation _
  rw [chord_formula, chord_formula, div_lt_div_iff₀ (by positivity) (by positivity)]
  have hsquare := mul_self_lt_mul_self hs hst
  nlinarith only [hsquare]

/-- Any two distinct outward positions admit a strictly intermediate chord comparison,
with the same radius. The witness is another finite ratio. -/
theorem refine_chord {s t : ℚ} (hs : 0 ≤ s) (hst : s < t) :
    ∃ p, comparison.Congruent (pivot,p) (pivot,reference) ∧
         comparison.lt (reference, tip s) (reference,p) ∧
         comparison.lt (reference,p) (reference, tip t) := by
  refine ⟨tip ((s+t)/2), fixed_arm _, chord_increases hs (by linarith), ?_⟩
  exact chord_increases (by linarith) (by linarith)

end RelationalSpace.Hinge
