import RelationalSpace.Constructible.IntersectionSteps
import RelationalSpace.Constructible.MarkedPlane

/-! Completeness of the observer's intersection lists in the equilateral frame.
The real plane is used here only to check the answers chosen by the record rules. -/

namespace RelationalSpace.Intersections

open QuadraticTower
variable {C : Type} {A : Arithmetic C} (I : Interpretation A)

def coords (p : Pair C) : Pair ℝ := (I.val p.1, I.val p.2)
def form (u : Pair ℝ) := u.1^2 + u.1*u.2 + u.2^2
def diff (p q : Pair ℝ) : Pair ℝ := (p.1-q.1, p.2-q.2)
def along (p d : Pair ℝ) (t : ℝ) : Pair ℝ := (p.1+t*d.1, p.2+t*d.2)
def det (d e : Pair ℝ) := d.1*e.2-d.2*e.1
def distanceSq (p q : Pair ℝ) := form (diff p q)

theorem form_pos (d : Pair ℝ) (h : d ≠ (0,0)) : 0 < form d := by
  by_cases hx : d.1 = 0
  · have hy : d.2 ≠ 0 := fun e => h (Prod.ext hx e)
    simp [form, hx, sq_pos_of_ne_zero hy]
  · unfold form
    nlinarith only [sq_nonneg (d.1 + 2*d.2), sq_pos_of_ne_zero hx]

theorem form_zero_iff (d : Pair ℝ) : form d = 0 ↔ d = (0,0) := by
  constructor
  · intro h
    by_contra ne
    exact (form_pos d ne).ne' h
  · rintro rfl; norm_num [form]

theorem diff_zero_iff (p q : Pair ℝ) : diff p q = (0,0) ↔ p = q := by
  simp [diff, Prod.ext_iff, sub_eq_zero]

@[simp] theorem coords_delta (p q : Pair C) : coords I (delta A p q) = diff (coords I p) (coords I q) := by
  simp [coords, delta, sub, I.add, I.neg, diff, sub_eq_add_neg]

@[simp] theorem coords_at (p d : Pair C) (t : C) :
    coords I (atParameter A p d t) = along (coords I p) (coords I d) (I.val t) := by
  simp [coords, atParameter, I.add, I.mul, along]

@[simp] theorem square_val (d : Pair C) : I.val (square A d) = form (coords I d) := by
  simp [square, coords, form, I.add, I.mul, pow_two]

@[simp] theorem separation_val (p q : Pair C) :
    I.val (separation A p q) = distanceSq (coords I p) (coords I q) := by
  simp [separation, distanceSq]

@[simp] theorem wedge_val (p q : Pair C) :
    I.val (wedge A p q) = det (coords I p) (coords I q) := by
  simp [wedge, sub, coords, det, I.add, I.neg, I.mul, sub_eq_add_neg]

theorem nonzero_iff (a : C) : nonzero A a = true ↔ I.val a ≠ 0 := by
  simp only [nonzero, Bool.or_eq_true, I.pos, I.neg, neg_pos]
  exact ⟨fun h => h.elim ne_of_gt ne_of_lt, fun h => (lt_or_gt_of_ne h).symm⟩

@[simp] theorem same_iff (a b : Pair C) : same A a b = true ↔ coords I a = coords I b := by
  simp [same, Bool.eq_false_iff, nonzero_iff I, distanceSq, form_zero_iff, diff_zero_iff]

theorem coords_lift (r : C) (hr : 0 < I.val r) (p : Pair C) :
    coords (adjoinValues r I hr) (lift A p) = coords I p := by
  dsimp only [coords, lift]
  exact Prod.ext (old_value r I _) (old_value r I _)

/-- Extending the coordinate records preserves distinctness of all held creations. -/
theorem lift_catalog_injective {M : Type} (s : Catalog M (Pair C)) (r : C) (hr : 0 < I.val r)
    (unique : Function.Injective (coords I ∘ s.address)) :
    Function.Injective (coords (adjoinValues r I hr) ∘ (s.map (lift A)).address) := by
  intro a b eq
  exact unique ((coords_lift I r hr _).symm.trans (eq.trans (coords_lift I r hr _)))

theorem line_param {d : Pair ℝ} (hd : d ≠ (0,0)) (p x : Pair ℝ) :
    det (diff x p) d = 0 ↔ ∃ t, x = along p d t := by
  constructor
  · intro onLine
    dsimp [det, diff] at onLine
    by_cases hx : d.1 = 0
    · have hy : d.2 ≠ 0 := fun e => hd (Prod.ext hx e)
      refine ⟨(x.2 - p.2) / d.2, Prod.ext ?_ ?_⟩
      · simp [along, hx] at *
        exact sub_eq_zero.mp (onLine.resolve_right hy)
      · dsimp [along]; field_simp; ring
    · refine ⟨(x.1 - p.1) / d.1, Prod.ext ?_ ?_⟩
      · dsimp [along]; field_simp; ring
      · dsimp [along]; field_simp; linarith only [onLine]
  · rintro ⟨t, rfl⟩; dsimp [det, diff, along]; ring

/-- A valid algebraic output, with all and only the stated geometric solutions. -/
def Specifies (out : Candidates C) (P : Pair ℝ → Prop) : Prop :=
  ∃ hr : 0 < I.val out.radicand, ∀ x, P x ↔
    x ∈ out.points.map (coords (adjoinValues out.radicand I hr))

private def linearTerm (p d : Pair ℝ) :=
  form (p.1+d.1, p.2+d.2) - form p - form d

private theorem circle_polynomial (p d o : Pair ℝ) (r t : ℝ) :
    distanceSq (along p d t) o = r ↔
      form d*(t*t) + linearTerm (diff p o) d*t + (distanceSq p o-r) = 0 := by
  rw [← sub_eq_zero]
  have eq : distanceSq (along p d t) o - r =
      form d*(t*t) + linearTerm (diff p o) d*t + (distanceSq p o-r) := by
    dsimp [distanceSq, along, linearTerm, diff, form]
    ring
  rw [eq]

theorem lineCircle_spec (p d o : Pair C) (r : C) (hd : coords I d ≠ (0,0)) :
    Specifies I (lineCircle A p d o r) (fun x =>
      det (diff x (coords I p)) (coords I d) = 0 ∧ distanceSq x (coords I o) = I.val r) := by
  let v := delta A p o
  let a := square A d
  let c := sub A (square A v) r
  let b := sub A (sub A (square A (A.add v.1 d.1, A.add v.2 d.2)) (square A v)) a
  let rad := rootRadicand A a b c
  have hr : 0 < I.val rad := rootRadicand_positive I a b c
  let J := adjoinValues rad I hr
  have va : I.val a = form (coords I d) := square_val I d
  have vc : I.val c = distanceSq (coords I p) (coords I o) - I.val r := by
    simp [c, v, sub, I.add, I.neg, distanceSq, sub_eq_add_neg]
  have vb : I.val b = linearTerm (diff (coords I p) (coords I o)) (coords I d) := by
    simp [b, a, v, delta, linearTerm, sub, I.add, I.neg, coords, diff, sub_eq_add_neg]
  have hit (t : ℝ) : distanceSq (along (coords I p) (coords I d) t) (coords I o) = I.val r ↔
      ∃ z ∈ roots A a b c, J.val z = t := by
    rw [circle_polynomial, ← va, ← vb, ← vc]
    exact roots_complete I a b c (va.trans_gt (form_pos _ hd)).ne' t
  refine ⟨hr, fun x => ?_⟩
  have atRoot (z : C × C) : coords J (atParameter (adjoin A rad) (lift A p) (lift A d) z) =
      along (coords I p) (coords I d) (J.val z) := by
    rw [coords_at J, coords_lift I rad hr, coords_lift I rad hr]
  change _ ↔ x ∈ ((roots A a b c).map (atParameter (adjoin A rad) (lift A p) (lift A d))).map (coords J)
  simp only [List.map_map, List.mem_map, Function.comp_apply,
    atRoot, line_param hd]
  constructor
  · rintro ⟨⟨t, rfl⟩, eq⟩
    obtain ⟨z,hz,rfl⟩ := (hit t).mp eq
    exact ⟨z,hz,rfl⟩
  · rintro ⟨z,hz,rfl⟩
    exact ⟨⟨_,rfl⟩, (hit _).mpr ⟨z,hz,rfl⟩⟩

private theorem miss_spec (P : Pair ℝ → Prop) (empty : ∀ x, ¬ P x) : Specifies I (miss A) P := by
  refine ⟨I.one.trans_gt zero_lt_one, fun x => ?_⟩
  simp [empty, miss]

private theorem singleton_spec (p : Pair C) (P : Pair ℝ → Prop)
    (atPoint : ∀ x, P x ↔ x = coords I p) :
    Specifies I ⟨A.one, [lift A p]⟩ P := by
  have hr : 0 < I.val A.one := I.one.trans_gt zero_lt_one
  exact ⟨hr, fun x => by simp [atPoint, coords_lift I _ hr]⟩

theorem det_along (p d q e : Pair ℝ) (t : ℝ) :
    det (diff (along p d t) q) e = t * det d e - det (diff q p) e := by
  dsimp [along, det, diff]; ring

theorem lineLine_spec (p d q e : Pair C) (hd : coords I d ≠ (0,0)) (out : Candidates C)
    (found : lineLine A p d q e = some out) : Specifies I out (fun x =>
      det (diff x (coords I p)) (coords I d) = 0 ∧ det (diff x (coords I q)) (coords I e) = 0) := by
  unfold lineLine at found
  dsimp only at found
  split at found
  next yes =>
    cases found
    apply singleton_spec
    have nonparallel := (nonzero_iff I _).mp yes
    rw [wedge_val] at nonparallel
    intro x
    rw [line_param hd]
    simp only [coords_at, I.mul, I.inv, wedge_val, coords_delta, ← div_eq_mul_inv]
    constructor
    · rintro ⟨⟨t, rfl⟩, h⟩
      rw [det_along] at h
      rw [(eq_div_iff nonparallel).mpr (sub_eq_zero.mp h)]
    · rintro rfl
      exact ⟨⟨_, rfl⟩, by rw [det_along, div_mul_cancel₀ _ nonparallel, sub_self]⟩
  next no =>
    split at found
    next yes =>
      cases found
      apply miss_spec
      intro x both
      obtain ⟨t, rfl⟩ := (line_param hd _ _).mp both.1
      have parallel : I.val (wedge A d e) = 0 := not_ne_iff.mp (fun h => no ((nonzero_iff I _).mpr h))
      have apart := (nonzero_iff I _).mp yes
      rw [wedge_val] at parallel
      rw [wedge_val, coords_delta] at apart
      have second := both.2
      rw [det_along, parallel, mul_zero, zero_sub, neg_eq_zero] at second
      exact apart second
    next => contradiction

private def perpendicular (d : Pair ℝ) : Pair ℝ := (-(d.1+(d.2+d.2)), (d.1+d.1)+d.2)

private theorem perpendicular_ne {d : Pair ℝ} (hd : d ≠ (0,0)) : perpendicular d ≠ (0,0) := by
  intro eq
  have hx := congrArg Prod.fst eq
  have hy := congrArg Prod.snd eq
  dsimp [perpendicular] at hx hy
  exact hd (Prod.ext (by linarith) (by linarith))

private theorem chord_condition (p q x : Pair ℝ) (r s : ℝ) (h : form (diff q p) ≠ 0) :
    let d := diff q p
    let t := (form d + (r-s)) / (form d + form d)
    det (diff x (along p d t)) (perpendicular d) =
      (distanceSq x p-r) - (distanceSq x q-s) := by
  dsimp only
  have identity (t : ℝ) :
      det (diff x (along p (diff q p) t)) (perpendicular (diff q p)) =
        distanceSq x p - distanceSq x q + form (diff q p) - t*(form (diff q p)+form (diff q p)) := by
    dsimp [distanceSq, form, diff, det, along, perpendicular]; ring
  rw [identity, div_mul_cancel₀ _ (by intro hz; apply h; linarith : form (diff q p) + form (diff q p) ≠ 0)]
  ring

theorem circleCircle_spec (p q : Pair C) (r s : C) (out : Candidates C)
    (found : circleCircle A p q r s = some out) : Specifies I out (fun x =>
      distanceSq x (coords I p) = I.val r ∧ distanceSq x (coords I q) = I.val s) := by
  unfold circleCircle at found
  dsimp only at found
  split at found
  next yes =>
    cases found
    have hk := (nonzero_iff I _).mp yes
    simp only [square_val, coords_delta] at hk
    have hd : diff (coords I q) (coords I p) ≠ (0,0) := fun e => hk ((form_zero_iff _).mpr e)
    let d := delta A q p
    let k := square A d
    let t := A.mul (A.add k (sub A r s)) (A.inv (A.add k k))
    let v := (A.neg (A.add d.1 (A.add d.2 d.2)), A.add (A.add d.1 d.1) d.2)
    have perp : coords I v = perpendicular (diff (coords I q) (coords I p)) := by
      simp [v, d, perpendicular, diff, coords, delta, sub, I.add, I.neg, sub_eq_add_neg]
    obtain ⟨hr, spec⟩ := lineCircle_spec I (atParameter A p d t) v p r
      (perp ▸ perpendicular_ne hd)
    refine ⟨hr, fun x => Iff.trans ?_ (spec x)⟩
    have vt : I.val t = (form (diff (coords I q) (coords I p)) + (I.val r-I.val s)) /
        (form (diff (coords I q) (coords I p)) + form (diff (coords I q) (coords I p))) := by
      simp [t,k,d,sub,I.add,I.neg,I.inv,I.mul,div_eq_mul_inv,sub_eq_add_neg]
    rw [coords_at, perp, vt, show coords I d = _ from coords_delta I q p]
    dsimp only
    rw [chord_condition (coords I p) (coords I q) x (I.val r) (I.val s) hk]
    constructor <;> rintro ⟨h₁,h₂⟩ <;> constructor <;> linarith
  next no =>
    split at found
    next yes =>
      cases found
      have zero : I.val (square A (delta A q p)) = 0 := not_ne_iff.mp (fun h => no ((nonzero_iff I _).mpr h))
      simp only [square_val, coords_delta, form_zero_iff, diff_zero_iff] at zero
      have ne := (nonzero_iff I _).mp yes
      simp only [sub, I.add, I.neg, ← sub_eq_add_neg, sub_ne_zero] at ne
      apply miss_spec
      intro x both
      exact ne (both.1.symm.trans (zero ▸ both.2))
    next => contradiction

def Incident : Locus (Pair ℝ) → Pair ℝ → Prop
  | .line a b, x => det (diff x a) (diff b a) = 0
  | .circle o u v, x => distanceSq x o = distanceSq u v

def Nondegenerate : Locus (Pair ℝ) → Prop
  | .line a b | .circle _ a b => a ≠ b

/-- A finite intersection instruction allows misses and excludes coincident loci. -/
def Admissible (l k : Locus (Pair ℝ)) : Prop :=
  Nondegenerate l ∧ Nondegenerate k ∧
    match l, k with
    | .line a b, .line c d =>
      det (diff b a) (diff d c) ≠ 0 ∨ det (diff c a) (diff d c) ≠ 0
    | .circle p a b, .circle q c d => q ≠ p ∨ distanceSq a b ≠ distanceSq c d
    | _, _ => True

theorem candidates_available (l k : Locus (Pair C)) :
    (∃ out, candidates A l k = some out) ↔ Admissible (l.map (coords I)) (k.map (coords I)) := by
  have usable (m : Locus (Pair C)) : valid A m = true ↔ Nondegenerate (m.map (coords I)) := by
    cases m <;> simp [valid, Locus.map, Nondegenerate, Bool.eq_false_iff, same_iff I]
  by_cases vl : valid A l = true
  · by_cases vk : valid A k = true
    · simp only [candidates, vl, vk, Bool.and_self, Bool.not_true, Bool.false_eq_true, ↓reduceIte,
        Admissible, (usable _).mp vl, (usable _).mp vk, true_and]
      cases l <;> cases k <;> simp only [lineLine, circleCircle, Locus.map]
      all_goals (try split_ifs) <;> simp_all [nonzero_iff I, coords_delta, square_val, form_zero_iff,
        diff_zero_iff, sub, I.add, I.neg, ← sub_eq_add_neg, sub_eq_zero]
    · simp [candidates, vl, Bool.eq_false_iff.mpr vk, Admissible, ← usable]
  · simp [candidates, Bool.eq_false_iff.mpr vl, Admissible, ← usable]

private theorem direction_ne (a b : Pair C) (h : valid A (.line a b) = true) :
    coords I (delta A b a) ≠ (0,0) := by
  simp only [coords_delta, ne_eq, diff_zero_iff]
  intro eq
  have tied := (same_iff I a b).mpr eq.symm
  simp [valid, tied] at h

theorem candidates_spec (l k : Locus (Pair C)) (out : Candidates C)
    (found : candidates A l k = some out) : Specifies I out (fun x =>
      Incident (l.map (coords I)) x ∧ Incident (k.map (coords I)) x) := by
  unfold candidates at found
  split at found
  · contradiction
  next usable =>
    have ⟨hl, hk⟩ : valid A l = true ∧ valid A k = true := by simpa using usable
    cases l with
    | line a b =>
      have hd := direction_ne I a b hl
      cases k with
      | line c d =>
        simpa only [coords_delta, Incident, Locus.map] using
          lineLine_spec I a (delta A b a) c (delta A d c) hd out found
      | circle o u v =>
        cases found
        simpa only [coords_delta, separation_val, Incident, Locus.map] using
          lineCircle_spec I a (delta A b a) o (separation A u v) hd
    | circle o u v =>
      cases k with
      | line a b =>
        cases found
        simpa only [coords_delta, separation_val, Incident, Locus.map, and_comm] using
          lineCircle_spec I a (delta A b a) o (separation A u v) (direction_ne I a b hk)
      | circle q c d =>
        simpa only [separation_val, Incident, Locus.map] using
          circleCircle_spec I o q (separation A u v) (separation A c d) out found

theorem map_map (l : Locus P) (f : P → Q) (g : Q → R) :
    (l.map f).map g = l.map (g ∘ f) := by cases l <;> rfl

/-- The returned labels denote exactly the common points. All earlier labels
keep their positions, and distinct creations still have distinct positions. -/
theorem construct_spec {M : Type} (s : Catalog M (Pair C)) (l k : Locus s.Point)
    (unique : Function.Injective (coords I ∘ s.address)) (out : Result A s)
    (found : construct A s l k = some out) :
    ∃ hr : 0 < I.val out.radicand,
      let value := coords (adjoinValues out.radicand I hr) ∘ out.placed.stage.address
      Function.Injective value ∧
      (∀ p, value (out.placed.old p) = coords I (s.address p)) ∧
      (∀ x, (Incident (l.map (coords I ∘ s.address)) x ∧ Incident (k.map (coords I ∘ s.address)) x) ↔
        x ∈ out.placed.points.map value) := by
  cases h : candidates A (l.map s.address) (k.map s.address) with
  | none => simp [construct, h] at found
  | some cs =>
    simp [construct, h] at found
    subst out
    obtain ⟨hr, spec⟩ := candidates_spec I _ _ cs h
    let J := adjoinValues cs.radicand I hr
    have inj := lift_catalog_injective I s cs.radicand hr unique
    obtain ⟨v, old, points⟩ := Catalog.insertAll_spec (coords J) _ (same_iff J)
      (s.map (lift A)) cs.points inj
    refine ⟨hr, v, fun p => (old p).trans (coords_lift I _ hr _), fun x => ?_⟩
    rw [points]
    simpa only [map_map] using spec x

theorem construct_cases {M : Type} (s : Catalog M (Pair C)) (l k : Locus s.Point)
    (out : Result A s) (found : construct A s l k = some out) (p : out.placed.stage.Point) :
    (∃ q, out.placed.old q = p) ∨ p ∈ out.placed.points := by
  cases h : candidates A (l.map s.address) (k.map s.address) with
  | none => simp [construct, h] at found
  | some cs =>
    simp [construct, h] at found
    subst out
    exact Catalog.insertAll_cases _ _ _ p

theorem less_iff {M : Type} (s : Catalog M (Pair C)) (p q : s.Point × s.Point) :
    less A s p q = true ↔ distanceSq (coords I (s.address p.1)) (coords I (s.address p.2)) <
      distanceSq (coords I (s.address q.1)) (coords I (s.address q.2)) := by
  simp [less, pairSeparation, sub, I.pos, I.add, I.neg, ← sub_eq_add_neg]

theorem equal_iff {M : Type} (s : Catalog M (Pair C)) (p q : s.Point × s.Point) :
    equal A s p q = true ↔ distanceSq (coords I (s.address p.1)) (coords I (s.address p.2)) =
      distanceSq (coords I (s.address q.1)) (coords I (s.address q.2)) := by
  rw [equal, Bool.not_eq_true', Bool.eq_false_iff, ne_eq, nonzero_iff I, not_ne_iff]
  simp only [sub, I.add, I.neg, ← sub_eq_add_neg, sub_eq_zero, pairSeparation, separation_val]
  exact eq_comm

private noncomputable def comparisonModel {M : Type} (s : Catalog M (Pair C)) (unique : Function.Injective (coords I ∘ s.address)) :
    Comparison s.Point :=
  let pos := coords I ∘ s.address
  let model := Comparison.ofMeasure (fun p : s.Point × s.Point => distanceSq (pos p.1) (pos p.2))
    (by intro a b; dsimp [distanceSq, form, diff]; ring)
    (by intros; simp [distanceSq, form, diff])
    (by
      intro a b ne
      have distinct := fun eq => ne (unique eq)
      simpa [distanceSq, form, diff] using
        form_pos (diff (pos a) (pos b)) (fun h => distinct ((diff_zero_iff _ _).mp h)))
  let tied p q := decidable_of_iff (equal A s p q = true) (by
      simp only [Tied, less_iff I, equal_iff I, not_lt, le_antisymm_iff, and_comm] :
        equal A s p q = true ↔ Tied (fun a b => less A s a b = true) p q)
  Comparison.ofDecision (less A s) model (less_iff I s) tied

def comparison {M : Type} (s : Catalog M (Pair C)) (h : Function.Injective (coords I ∘ s.address)) :
    Comparison s.Point :=

  { lt := fun p q => less A s p q = true
    decidableLt := fun _ _ => inferInstance
    decidableCongruent := fun p q => decidable_of_iff (equal A s p q = true) (by
      simp only [Tied, less_iff I, equal_iff I, not_lt, le_antisymm_iff, and_comm])
    order := (comparisonModel I s h).order
    reverse := (comparisonModel I s h).reverse
    diagonal := (comparisonModel I s h).diagonal
    positive := (comparisonModel I s h).positive }

end RelationalSpace.Intersections
