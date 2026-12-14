import RelationalSpace.Constructible.RationalPlane
import RelationalSpace.Constructible.QuadraticRoots
import RelationalSpace.Constructible.CatalogModel
import RelationalSpace.Finite.Creation

/-! Interpret the mark-based plane rule. All arithmetic in this file verifies
the construction; the steps that choose rankings use only the observer module. -/

namespace RelationalSpace.RatioPlane

variable {M : Type*}

namespace Record

private def num (a : Record M) : ℚ := a.positive.length - (a.negative.length : ℚ)
private def den (a : Record M) : ℚ := a.denominator.length

private theorem den_pos (a : Record M) : 0 < a.den := by
  simp only [den, denominator, List.length_cons, Nat.cast_add, Nat.cast_one]
  positivity

private theorem value_div (a : Record M) : a.value = a.num / a.den := by
  simp [value, num, den, denominator]

private theorem combined_value (a b : Record M) (p n : List M) :
    (withProductDenominator a b p n).value =
      ((p.length : ℚ) - n.length) / (a.den * b.den) := by
  dsimp [value, withProductDenominator, den, denominator]
  simp only [List.length_append, Eudoxus.copies_length, List.length_cons,
    Nat.cast_add, Nat.cast_mul, Nat.cast_one]
  congr 1
  ring

@[simp] theorem blank_value (mark : M) : (blank mark).value = 0 := by simp [value, blank]
@[simp] theorem unit_value (mark : M) : (unit mark).value = 1 := by simp [value, unit]
@[simp] theorem neg_value (a : Record M) : a.neg.value = -a.value := by
  simp only [value, neg]; ring

@[simp] theorem add_value (a b : Record M) : (a.add b).value = a.value + b.value := by
  rw [add, combined_value, value_div a, value_div b]
  simp only [List.length_append, Eudoxus.copies_length, Nat.cast_add, Nat.cast_mul]
  change (_ - _) / (a.den * b.den) =
    ((a.positive.length : ℚ) - a.negative.length) / a.den +
    ((b.positive.length : ℚ) - b.negative.length) / b.den
  change (b.den * _ + a.den * _ - (b.den * _ + a.den * _)) / _ = _
  field_simp [(den_pos a).ne', (den_pos b).ne']
  ring

@[simp] theorem sub_value (a b : Record M) : (a.sub b).value = a.value - b.value := by
  simp [sub, sub_eq_add_neg]

@[simp] theorem mul_value (a b : Record M) : (a.mul b).value = a.value * b.value := by
  rw [mul, combined_value, value_div a, value_div b, div_mul_div_comm]
  simp only [List.length_append, Eudoxus.copies_length, Nat.cast_add, Nat.cast_mul, num]
  congr 1
  ring

@[simp] theorem positive_iff (a : Record M) : a.isPositive = true ↔ 0 < a.value := by
  rw [isPositive, Ruler.shorter_iff, value_div, lt_div_iff₀ (den_pos a)]
  simp only [zero_mul, num, sub_pos, Nat.cast_lt]

@[simp] theorem zero_iff (a : Record M) : a.isZero = true ↔ a.value = 0 := by
  rw [isZero, Ruler.sameSize_iff, value_div, div_eq_zero_iff]
  simp [num, sub_eq_zero, (den_pos a).ne']

@[simp] theorem less_iff (a b : Record M) : a.less b = true ↔ a.value < b.value := by
  simp [less]
@[simp] theorem equal_iff (a b : Record M) : a.equal b = true ↔ a.value = b.value := by
  rw [equal, zero_iff, sub_value, sub_eq_zero, eq_comm]

@[simp] theorem inv_value (a : Record M) : a.inv.value = a.value⁻¹ := by
  have distance := Ruler.gap_length a.positive a.negative
  unfold inv
  split
  next empty =>
    rw [empty, List.length_nil] at distance
    have same : a.positive.length = a.negative.length := by
      unfold Nat.dist at distance
      omega
    simp [value, blank, same]
  next m tail nonempty =>
    rw [nonempty, List.length_cons] at distance
    split
    next hp =>
      have lt := (Ruler.shorter_iff _ _).mp hp
      rw [Nat.dist_eq_sub_of_le_right lt.le] at distance
      have diff : (tail.length : ℚ) + 1 = a.positive.length - (a.negative.length : ℚ) := by
        apply eq_sub_of_add_eq
        exact_mod_cast (show tail.length + 1 + a.negative.length = a.positive.length by omega)
      simp [value, denominator, diff]
    next hn =>
      have le : a.positive.length ≤ a.negative.length := le_of_not_gt (fun lt => hn ((Ruler.shorter_iff _ _).mpr lt))
      rw [Nat.dist_eq_sub_of_le le] at distance
      have diff : (tail.length : ℚ) + 1 = a.negative.length - (a.positive.length : ℚ) := by
        apply eq_sub_of_add_eq
        exact_mod_cast (show tail.length + 1 + a.positive.length = a.negative.length by omega)
      simp only [value, denominator, List.length_nil, Nat.cast_zero, zero_sub,
        List.length_cons, Nat.cast_add, Nat.cast_one, diff, inv_div]
      rw [← neg_sub (a.positive.length : ℚ) a.negative.length, neg_div_neg_eq]

private theorem groups_count (mark : M) (tail xs needed done out : List M)
    (h : groups mark tail xs needed done = some out) :
    out.length * (tail.length + 1) + needed.length =
      xs.length + done.length * (tail.length + 1) + tail.length := by
  induction xs generalizing needed done with
  | nil =>
    simp only [groups] at h
    split at h
    next yes =>
      cases h
      simp [(Ruler.sameSize_iff _ _).mp yes]
    next => contradiction
  | cons _ xs ih =>
    cases needed with
    | nil =>
      have next := ih tail (mark :: done) h
      simp only [List.length_cons, Nat.add_mul, one_mul, List.length_nil] at *
      omega
    | cons _ needed =>
      have next := ih needed done h
      simp only [List.length_cons] at *
      omega

private theorem quotient_count (mark : M) (tail xs out : List M)
    (h : groups mark tail xs tail [] = some out) : out.length * (tail.length+1) = xs.length := by
  simpa using groups_count mark tail xs tail [] out h

private theorem reduceBy_value (a : Record M) (fs : List M) : (a.reduceBy fs).value = a.value := by
  induction fs with
  | nil => rfl
  | cons f fs ih =>
    unfold reduceBy
    split
    next p n d ds hp hn hd =>
      have pos := quotient_count _ _ _ _ hp
      have neg := quotient_count _ _ _ _ hn
      have den := quotient_count _ _ _ _ hd
      simp only [denominator, List.length_cons] at den
      have denom : (ds.length+1 : ℚ) * (fs.length+1) = a.remainingDenominator.length+1 := by exact_mod_cast den
      have pp : (p.length : ℚ) * (fs.length+1) = a.positive.length := by exact_mod_cast pos
      have nn : (n.length : ℚ) * (fs.length+1) = a.negative.length := by exact_mod_cast neg
      simp only [value]
      rw [← pp, ← nn, ← denom, ← sub_mul, mul_div_mul_right _ _ (by positivity)]
    next => exact ih

@[simp] theorem reduced_value (a : Record M) : a.reduced.value = a.value := by
  simp [reduced, reduceBy_value]

end Record

def Address.coords (a : Address M) : Point := (a.1.value, a.2.value)

theorem sameAddress_iff (a b : Address M) : sameAddress a b = true ↔ a.coords = b.coords := by
  simp [sameAddress, Address.coords, Prod.ext_iff]

theorem separationRecord_value (a b : Address M) :
    (separationRecord a b).value = separation (a.coords, b.coords) := by
  simp [separationRecord, Address.coords, separation, normSq, pow_two]

def Stage.coords (s : Stage M) (p : s.Point) := (s.address p).coords
def Stage.Valid (s : Stage M) := Function.Injective s.coords

theorem Stage.less_iff (s : Stage M) (p q : s.Point × s.Point) :
    s.less p q = true ↔ comparison.lt (s.coords p.1, s.coords p.2) (s.coords q.1, s.coords q.2) := by
  change _ ↔ separation _ < separation _
  simp [Stage.less, separationRecord_value, Stage.coords]

theorem Stage.equal_iff (s : Stage M) (p q : s.Point × s.Point) :
    s.equal p q = true ↔ comparison.Congruent (s.coords p.1, s.coords p.2) (s.coords q.1, s.coords q.2) := by
  rw [congruent_iff]
  simp [Stage.equal, separationRecord_value, Stage.coords]

/-- Coherence of both executable decisions at every valid stage. -/
def Stage.comparison (s : Stage M) (h : s.Valid) : Comparison s.Point :=
  let model := Creation.restrict RatioPlane.comparison ⟨s.coords, h⟩
  Comparison.ofDecision s.less model s.less_iff fun p q =>
    decidable_of_iff (s.equal p q = true) (by
      simp only [Tied, s.less_iff, s.equal_iff, Comparison.Congruent])

theorem Stage.place_spec (s : Stage M) (r : Address M) (h : s.Valid) :
    let placed := s.place r
    (Stage.Valid placed.stage) ∧ (∀ p, (Stage.coords placed.stage) (placed.old p) = s.coords p) ∧
      (Stage.coords placed.stage) placed.point = r.coords :=
  Catalog.insert_spec Address.coords sameAddress sameAddress_iff s r h

theorem Stage.place_preserves (s : Stage M) (r : Address M) (h : s.Valid) :
    ((Stage.comparison (s.place r).stage) (s.place_spec r h).1).PreservesRanking (s.comparison h) (s.place r).old := by
  intro a b c d
  change (Stage.less (s.place r).stage) _ _ = true ↔ s.less _ _ = true
  simp only [Stage.less_iff, (s.place_spec r h).2.1]

theorem Stage.fromGrid_coords (g : Ruler.Grid M) (p : g.Point) :
    (fromGrid g).coords p = (g.value p, 0) := by
  simp [Stage.coords, fromGrid, Address.coords, Ruler.Grid.value, Ruler.Grid.scale, Record.value, Record.blank]

theorem Stage.fromGrid_valid (g : Ruler.Grid M) (h : g.Valid) : (fromGrid g).Valid := by
  intro a b eq
  exact h (congrArg Prod.fst ((fromGrid_coords g a).symm.trans (eq.trans (fromGrid_coords g b))))

/-- Along the starting ruler ordering by squared separation gives its original order. -/
theorem Stage.fromGrid_preserves (g : Ruler.Grid M) (h : g.Valid) :
    ((fromGrid g).comparison (fromGrid_valid g h)).PreservesRanking (g.comparison h) id := by
  intro a b c d
  change (fromGrid g).less (a,b) (c,d) = true ↔ g.less (a,b) (c,d) = true
  rw [Stage.less_iff, g.less_iff]
  change separation _ < separation _ ↔ _
  simp only [fromGrid_coords, separation, normSq, sub_self, mul_zero, zero_pow (by decide : 2 ≠ 0), add_zero]
  rw [sq_lt_sq, abs_sub_comm (g.value b) (g.value a), abs_sub_comm (g.value d) (g.value c)]

theorem Stage.third_spec (s : Stage M) (a b : s.Point) (h : s.Valid) :
    let placed := s.third a b
    (Stage.Valid placed.stage) ∧ (∀ p, (Stage.coords placed.stage) (placed.old p) = s.coords p) ∧
      (Stage.coords placed.stage) placed.point = RatioPlane.third (s.coords a) (s.coords b) := by
  obtain ⟨v, old, new⟩ := s.place_spec _ h
  refine ⟨v, old, new.trans ?_⟩
  simp [Address.coords, Stage.coords, RatioPlane.third, add_assoc]

/-- Every finite placement preserves previous rankings and realizes the requested
record pair. Use two externally chosen rationals here only to characterize the
range of the number-free placement rule. -/
theorem Stage.rational_reach (s : Stage M) (h : s.Valid) (x : RatioPlane.Point) :
    ∃ r : Address M, (Stage.coords (s.place r).stage) (s.place r).point = x := by
  let r : Address M := (record s.mark x.1, record s.mark x.2)
  exact ⟨r, (s.place_spec r h).2.2.trans (by simp [r, Address.coords, value_record])⟩

/-- An equilateral tip on any distinct created base, obtained by the record
procedure. Both arm ties and distinctness concern the actual new stage. -/
theorem Stage.third_geometry (s : Stage M) (h : s.Valid) {a b : s.Point} (distinct : a ≠ b) :
    let placed := s.third a b
    let D := (Stage.comparison placed.stage) (s.third_spec a b h).1
    D.PreservesRanking (s.comparison h) placed.old ∧
      placed.point ≠ placed.old a ∧ placed.point ≠ placed.old b ∧
      D.Congruent (placed.old a, placed.point) (placed.old a, placed.old b) ∧
      D.Congruent (placed.old b, placed.point) (placed.old a, placed.old b) := by
  obtain ⟨v, old, atTip⟩ := s.third_spec a b h
  let placed := s.third a b
  have transfer (p q : placed.stage.Point × placed.stage.Point) :
      ((Stage.comparison placed.stage) v).Congruent p q ↔
        RatioPlane.comparison.Congruent ((Stage.coords placed.stage) p.1, (Stage.coords placed.stage) p.2)
          ((Stage.coords placed.stage) q.1, (Stage.coords placed.stage) q.2) := by
    change (¬ (Stage.less placed.stage) p q = true) ∧ (¬ (Stage.less placed.stage) q p = true) ↔ _
    simp only [Stage.less_iff, Comparison.Congruent, Tied]
  have ties := third_equidistant (s.coords a) (s.coords b)
  have left := (transfer (placed.old a, placed.point) (placed.old a, placed.old b)).mpr
    (by simpa only [placed, old, atTip] using ties.1)
  have right := (transfer (placed.old b, placed.point) (placed.old a, placed.old b)).mpr
    (by simpa only [placed, old, atTip] using ties.2)
  have base : placed.old a ≠ placed.old b := by
    intro eq
    apply distinct
    apply h
    simpa only [placed, old] using congrArg (Stage.coords placed.stage) eq
  refine ⟨s.place_preserves _ h, ?_, ?_, left, right⟩
  · intro eq
    rw [eq] at left
    exact base (((Stage.comparison placed.stage) v).congruent_diagonal_iff.mp
      (((Stage.comparison placed.stage) v).congruent_equivalence.symm left))
  · intro eq
    rw [eq] at right
    exact base (((Stage.comparison placed.stage) v).congruent_diagonal_iff.mp
      (((Stage.comparison placed.stage) v).congruent_equivalence.symm right))

end RelationalSpace.RatioPlane

namespace RelationalSpace.QuadraticTower

/-- The base stage of the square-root construction is supplied by mark records. -/
def markValues {M : Type} (mark : M) : Interpretation (marks mark) where
  val a := (a.value : ℝ)
  zero := by simp [marks]
  one := by simp [marks]
  add x y := by simp [marks]
  neg x := by simp [marks]
  mul x y := by simp [marks]
  inv x := by simp [marks]
  pos x := by simp [marks]

end RelationalSpace.QuadraticTower
