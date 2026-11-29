import RelationalCrypto.Models.Ruler
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-! The rational value of an address certifies the comparisons on a finite grid.
A valid grid assigns different positions to different creations. -/

namespace RelationalCrypto.Eudoxus

theorem copies_length {M : Type*} (xs ys : List M) :
    (Eudoxus.copies xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [Eudoxus.copies]
  | cons m xs ih =>
    change (ys ++ Eudoxus.copies xs ys).length = _
    simp [ih, Nat.add_mul, Nat.add_comm]

end RelationalCrypto.Eudoxus

namespace RelationalCrypto.Ruler
variable {M : Type*}

private theorem find_some (s : List M) (test : Point s → Bool) (p : Point s)
    (found : findPoint s test = some p) : test p = true := by
  induction s with
  | nil =>
    cases p
    simpa [findPoint] using found
  | cons m s ih =>
    simp only [findPoint] at found
    split at found
    next h => cases found; exact h
    next h =>
      cases e : findPoint s (fun p => test (some p)) with
      | none => simp [e] at found
      | some q =>
        rw [e] at found
        cases found
        exact ih _ _ e

private theorem find_none (s : List M) (test : Point s → Bool) (h : findPoint s test = none)
    (p : Point s) : test p = false := by
  induction s with
  | nil => cases p; simpa [findPoint] using h
  | cons m s ih =>
    simp only [findPoint] at h
    split at h
    next => contradiction
    next hn =>
      cases p with
      | none => simpa using hn
      | some p => exact ih _ (Option.map_eq_none_iff.mp h) p

def Grid.value (g : Grid M) (p : g.Point) : ℚ := ((g.address p).length - (g.originAddress.length : ℚ)) / (g.scale.length : ℚ)

def Grid.Valid (g : Grid M) : Prop := Function.Injective g.value

theorem Grid.scale_pos (g : Grid M) : 0 < (g.scale.length : ℚ) := by
  simp only [Grid.scale, List.length_cons, Nat.cast_add, Nat.cast_one]
  positivity

theorem Grid.value_eq (g : Grid M) {a b : g.Point} :
    g.value a = g.value b ↔ (g.address a).length = (g.address b).length := by
  simp [Grid.value, div_left_inj' (g.scale_pos.ne')]

theorem uniform_valid (mark : M) (s : List M) : (uniform mark s).Valid := by
  intro a b e
  exact index_injective s ((Grid.value_eq _).mp e)

theorem Grid.rescale_scale (g : Grid M) (extra : List M) :
    (g.rescale extra).scale.length = (extra.length + 1) * g.scale.length := by
  simp [Grid.rescale, Grid.scale, Eudoxus.copies_length]
  ring

theorem Grid.rescale_value (g : Grid M) (extra : List M) (p : g.Point) :
    (g.rescale extra).value p = g.value p := by
  simp only [Grid.value]
  rw [g.rescale_scale]
  simp only [Grid.rescale, List.length_append, Eudoxus.copies_length,
    Nat.cast_add, Nat.cast_mul, Nat.cast_one]
  have hs := g.scale_pos
  have count : 0 < (extra.length : ℚ) + 1 := by positivity
  field_simp
  ring

theorem Grid.rescale_valid (g : Grid M) (extra : List M) (valid : g.Valid) :
    (g.rescale extra).Valid := fun _ _ eq => valid (by simpa only [g.rescale_value] using eq)

theorem Grid.refine_value (g : Grid M) (p : g.Point) : g.refine.value p = g.value p :=
  g.rescale_value [g.mark] p

theorem Grid.refine_valid (g : Grid M) (h : g.Valid) : g.refine.Valid :=
  g.rescale_valid [g.mark] h

private theorem same_size (xs ys : List M) :
    (!shorter xs ys && !shorter ys xs) = true ↔ xs.length = ys.length := by
  simp only [Bool.and_eq_true, Bool.not_eq_true', Bool.eq_false_iff, ne_eq, shorter_iff]
  omega

theorem Grid.fresh_valid (g : Grid M) (r : List M) (h : g.Valid)
    (fresh : ∀ p, (g.address p).length ≠ r.length) : (g.fresh r).grid.Valid := by
  intro a b eq
  change Option g.Point at a b
  have positions := (Grid.value_eq _).mp eq
  cases a <;> cases b
  · rfl
  · exact (fresh _ positions.symm).elim
  · exact (fresh _ positions).elim
  · exact congrArg some (h ((Grid.value_eq _).mpr positions))

theorem address_bound (s : List M) (addr : Point s → List M) (p : Point s) :
    (addr p).length ≤ (collectAddresses s addr).length := by
  induction s with
  | nil => cases p; exact le_rfl
  | cons m s ih =>
    cases p with
    | none => simp [collectAddresses]
    | some p =>
      have le := ih (fun x => addr (some x)) p
      simp only [collectAddresses, List.length_append]
      omega

/-- Properties common to reusing a label and creating a fresh label. -/
theorem Grid.place_spec (g : Grid M) (r : List M) (h : g.Valid) :
    let placed := g.place r
    placed.grid.Valid ∧ (∀ p, placed.grid.value (placed.old p) = g.value p) ∧
      placed.grid.value placed.point = (r.length - (g.originAddress.length : ℚ)) / g.scale.length := by
  dsimp only [Grid.place]
  split
  next p found =>
    refine ⟨h, fun _ => rfl, ?_⟩
    have yes := find_some _ _ _ found
    have same := (same_size _ _).mp yes
    simp [Grid.value, same]
  next missing =>
    refine ⟨?_, fun _ => rfl, rfl⟩
    apply g.fresh_valid r h
    intro p same
    have no := find_none _ _ missing p
    exact Bool.noConfusion (no.symm.trans ((same_size _ _).mpr same))

theorem Grid.midpoint_spec (g : Grid M) (a b : g.Point) (h : g.Valid) :
    let mid := g.midpoint a b
    mid.grid.Valid ∧ (∀ p, mid.grid.value (mid.old p) = g.value p) ∧
      mid.grid.value mid.point = (g.value a + g.value b) / 2 := by
  obtain ⟨valid, old, new⟩ := g.refine.place_spec (g.address a ++ g.address b) (g.refine_valid h)
  refine ⟨valid, fun p => (old p).trans (g.refine_value p), new.trans ?_⟩
  simp [Grid.value, Grid.refine, Grid.rescale, Eudoxus.copies, Grid.scale]
  field_simp
  ring

/-- The metatheoretic fraction is determined by the two mark records. The
endpoints of the base have already been created, and retain their positions. -/
theorem Grid.divide_spec (g : Grid M) (a b : g.Point) (l r : List M) (h : g.Valid) :
    let result := g.divide a b l r
    result.grid.Valid ∧ (∀ p, result.grid.value (result.old p) = g.value p) ∧
      result.grid.value result.point = g.value a +
        ((l.length + 1 : ℚ) / ((l.length + 1) + (r.length + 1))) * (g.value b - g.value a) := by
  let extra := l ++ g.mark :: r
  let addr := Eudoxus.copies (g.mark :: r) (g.address a) ++ Eudoxus.copies (g.mark :: l) (g.address b)
  obtain ⟨valid, old, pos⟩ := (g.rescale extra).place_spec addr (g.rescale_valid extra h)
  refine ⟨valid, fun p => (old p).trans (g.rescale_value extra p), pos.trans ?_⟩
  rw [g.rescale_scale]
  simp only [addr, extra, Grid.rescale, Grid.value, List.length_append, Eudoxus.copies_length, List.length_cons,
    Nat.cast_add, Nat.cast_mul, Nat.cast_one]
  have hs := g.scale_pos
  have hl : (0 : ℚ) ≤ l.length := Nat.cast_nonneg _
  have hr : (0 : ℚ) ≤ r.length := Nat.cast_nonneg _
  field_simp
  ring

theorem Grid.shift_value (g : Grid M) (r : List M) (p : g.Point) :
    (g.shift r).value p = g.value p := by
  simp [Grid.value, Grid.shift, Grid.scale]

theorem Grid.double_spec (g : Grid M) (a b : g.Point) (h : g.Valid) :
    let doubled := g.doubleFrom a b
    doubled.grid.Valid ∧ (∀ p, doubled.grid.value (doubled.old p) = g.value p) ∧
      doubled.grid.value doubled.point = 2 * g.value b - g.value a := by
  let shifted := g.shift (g.address a)
  have valid : shifted.Valid := fun p q e => h (by simpa [shifted, Grid.shift_value] using e)
  obtain ⟨v, old, new⟩ := shifted.place_spec (g.address b ++ g.address b) valid
  refine ⟨v, fun p => (old p).trans (g.shift_value _ _), new.trans ?_⟩
  simp [shifted, Grid.shift, Grid.scale, Grid.value]
  ring

theorem Grid.atMost_iff (g : Grid M) (a b : g.Point) :
    g.atMost a b = true ↔ g.value a ≤ g.value b := by
  simp [Grid.atMost, Bool.eq_false_iff, ne_eq, shorter_iff, Grid.value,
    div_le_div_iff_of_pos_right g.scale_pos]

theorem Grid.distance (g : Grid M) (p : g.Point × g.Point) :
    |g.value p.1 - g.value p.2| = (g.interval p).length / (g.scale.length : ℚ) := by
  rw [Grid.value, Grid.value, ← sub_div, abs_div, abs_of_pos g.scale_pos]
  congr 1
  rw [sub_sub_sub_cancel_right]
  rw [Grid.interval, gap_length]
  rcases le_total (g.address p.1).length (g.address p.2).length with h | h
  · rw [Nat.dist_eq_sub_of_le h, Nat.cast_sub h, abs_of_nonpos (sub_nonpos.mpr (by exact_mod_cast h))]
    ring
  · rw [Nat.dist_eq_sub_of_le_right h, Nat.cast_sub h, abs_of_nonneg (sub_nonneg.mpr (by exact_mod_cast h))]

theorem Grid.less_iff (g : Grid M) (p q : g.Point × g.Point) :
    g.less p q = true ↔ |g.value p.1 - g.value p.2| < |g.value q.1 - g.value q.2| := by
  rw [Grid.less, shorter_iff, g.distance p, g.distance q, div_lt_div_iff_of_pos_right g.scale_pos]
  exact_mod_cast Iff.rfl

def Grid.comparison (g : Grid M) (h : g.Valid) : Comparison g.Point :=
  let model := Comparison.ofMeasure (fun p : g.Point × g.Point => |g.value p.1 - g.value p.2|)
    (fun _ _ => abs_sub_comm ..) (by simp)
    (by intro a b ne; simpa using abs_pos.mpr (sub_ne_zero.mpr (fun e => ne (h e))))
  Comparison.ofDecision g.less model g.less_iff

theorem Grid.between_of_le (g : Grid M) (h : g.Valid) {a b c : g.Point}
    (ab : g.value a ≤ g.value b) (bc : g.value b ≤ g.value c) :
    (g.comparison h).Between a b c := by
  apply (g.comparison h).between_iff.mpr
  intro x hx hy
  have bound {p q : g.Point} (mem : x ∈ (g.comparison h).ball p q) :
      |g.value p - g.value x| ≤ |g.value p - g.value q| :=
    le_of_not_gt fun gt => (g.comparison h).le_iff.mp mem ((g.less_iff (p,q) (p,x)).mpr gt)
  have ha := bound hx
  have hc := bound hy
  rw [abs_of_nonpos (sub_nonpos.mpr ab), abs_le] at ha
  rw [abs_of_nonneg (sub_nonneg.mpr bc), abs_le] at hc
  apply h
  linarith

/-- The midpoint request preserves every old comparison and realizes a unique
equidistant point between the endpoints in the domain of actual creations. -/
theorem Grid.midpoint_geometry (g : Grid M) (a b : g.Point) (h : g.Valid) :
    let mid := g.midpoint a b
    ∃ valid : mid.grid.Valid,
      (mid.grid.comparison valid).PreservesRanking (g.comparison h) mid.old ∧
      ∀ x, (mid.grid.comparison valid).Between (mid.old a) x (mid.old b) ∧
        (mid.grid.comparison valid).Congruent (mid.old a,x) (mid.old b,x) ↔ x = mid.point := by
  obtain ⟨valid, old, center⟩ := g.midpoint_spec a b h
  let mid := g.midpoint a b
  let C := mid.grid.comparison valid
  have tie (x : mid.grid.Point) : C.Congruent (mid.old a,x) (mid.old b,x) ↔
      |g.value a - mid.grid.value x| = |g.value b - mid.grid.value x| := by
    change (¬ mid.grid.less _ _ = true) ∧ (¬ mid.grid.less _ _ = true) ↔ _
    rw [Grid.less_iff, Grid.less_iff]
    simp only [mid, old, not_lt]
    exact ⟨fun ⟨ba, ab⟩ => le_antisymm ab ba, fun e => ⟨e.ge, e.le⟩⟩
  refine ⟨valid, fun p q r s => ?_, fun x => ⟨?_, ?_⟩⟩
  · change mid.grid.less _ _ = true ↔ g.less _ _ = true
    simp only [Grid.less_iff, mid, old]
  · rintro ⟨between, tied⟩
    apply valid
    rw [center]
    rcases abs_eq_abs.mp ((tie _).mp tied) with eq | eq
    · have ab := h (by linarith : g.value a = g.value b)
      subst b
      have e := C.between_self.mp between
      rw [e, old]
      ring
    · linarith

  · rintro rfl
    constructor
    · rcases le_total (g.value a) (g.value b) with ab | ba
      · apply mid.grid.between_of_le valid <;> rw [old, center] <;> linarith
      · apply C.between_comm.mpr
        apply mid.grid.between_of_le valid <;> rw [old, center] <;> linarith
    · apply (tie _).mpr
      rw [center, abs_eq_abs]
      right; ring

end RelationalCrypto.Ruler
