import RelationalCrypto.Models.InspectionRuler
import RelationalCrypto.Observer.IntersectionScan
import RelationalCrypto.Observer.SwingSelection
import RelationalCrypto.Models.QuarterMarker

/-! Execution of the signed swing's final comparison on held creations. -/

open RelationalSpace RelationalTime

namespace RelationalCrypto.EvaluationCost

theorem answer_locus (C : ObserverAxioms.Comparison P) (l : TieLocus P) (x : P) :
    DifferenceTest.answer C (l.question x) = true ↔ l.Holds C x := by
  cases l <;> simp [TieLocus.question, TieLocus.differences, DifferenceTest.answer, TieLocus.Holds,
    Comparison.sphereAt, Comparison.bisector]

theorem checkBoth_spec (C : ObserverAxioms.Comparison P) (l k : TieLocus P) (x : P) :
    let run := (checkBoth l k x).run (DifferenceTest.answer C)
    (run.1 = true ↔ l.Holds C x ∧ k.Holds C x) ∧
    run.2 = l.question x :: (if DifferenceTest.answer C (l.question x) then [k.question x] else []) := by
  have first := answer_locus C l x
  have second := answer_locus C k x
  cases h : DifferenceTest.answer C (l.question x) <;>
    simp [checkBoth, InspectionTree.run, h, ← first, ← second]

/-- Repetitions in the presentation are charged each time they are tested. -/
theorem scan_spec (C : ObserverAxioms.Comparison P) (l k : TieLocus P) (xs : List P) :
    let run := scan C l k xs
    (∀ x, x ∈ run.1 ↔ x ∈ xs ∧ l.Holds C x ∧ k.Holds C x) ∧
    run.2.length = xs.length + (xs.filter (fun x => DifferenceTest.answer C (l.question x))).length := by
  induction xs with
  | nil => simp [scan,scanWith]
  | cons x xs ih =>
    obtain ⟨hit, questions⟩ := checkBoth_spec C l k x
    obtain ⟨members, count⟩ := ih
    dsimp only at hit questions members count ⊢
    constructor
    · intro y
      cases h : ((checkBoth l k x).run (DifferenceTest.answer C)).1
      · simp only [scan,scanWith, h, Bool.false_eq_true, ite_false, members, List.mem_cons]
        have miss : ¬ (l.Holds C x ∧ k.Holds C x) := fun yes => Bool.noConfusion (h.symm.trans (hit.mpr yes))
        aesop
      · simp only [scan,scanWith, h, ite_true, List.mem_cons, members]
        have both := hit.mp h
        aesop
    · simp only [scan,scanWith, List.length_append, questions, count, List.length_cons, List.filter_cons]
      cases DifferenceTest.answer C (l.question x) <;> simp <;> omega

/-- Checking the circles of radius ab about a and b in different orders
can change the cost even on the same creation, with no padding. -/
theorem circle_order_cost (C : ObserverAxioms.Comparison P) (a b : P) (distinct : a ≠ b) :
    let first := TieLocus.circle a (a, b)
    let second := TieLocus.circle b (a, b)
    let read := DifferenceTest.answer C
    (checkBoth first second a).run read = (false, [first.question a]) ∧
    (checkBoth second first a).run read = (false, [second.question a, first.question a]) := by
  let first := TieLocus.circle a (a, b)
  let second := TieLocus.circle b (a, b)
  have off : DifferenceTest.answer C (first.question a) = false :=
    Bool.eq_false_iff.mpr fun test => ((answer_locus C first a).mp test).1 (C.positive distinct)
  have onCircle : DifferenceTest.answer C (second.question a) = true :=
    (answer_locus C second a).mpr ⟨C.order.irrefl _, C.order.irrefl _⟩
  change (checkBoth first second a).run _ = _ ∧ (checkBoth second first a).run _ = _
  simp [checkBoth, InspectionTree.run, off, onCircle]
  exact ⟨rfl, rfl, rfl⟩

theorem heldPoints_complete (steps : List M) (x : Ruler.Point steps) : x ∈ heldPoints steps := by
  induction steps with
  | nil => cases x; simp [heldPoints]
  | cons _ steps ih =>
    cases x with
    | none => simp [heldPoints]
    | some p => exact List.mem_cons_of_mem _ (List.mem_map.mpr ⟨p, ih p, rfl⟩)

theorem heldPoints_nodup (steps : List M) : (heldPoints steps).Nodup := by
  induction steps with
  | nil => simp [heldPoints]
  | cons _ steps ih =>
    exact List.nodup_cons.mpr ⟨by simp, ih.map (Option.some_injective _)⟩

open Intersections

/-- Interpret the two kinds of tie tests as the loci in the geometric schedule.
The bisector is the line through both equilateral tips. -/
def TieLocus.locus (s : Frame M) : TieLocus s.Point → Locus (Pair ℝ)
  | .circle o (a, b) => .circle (s.pos o) (s.pos a) (s.pos b)
  | .bisector a b => .line (secondTip (s.pos a) (s.pos b)) (firstTip (s.pos a) (s.pos b))

theorem holds_iff_incident (s : Frame M) (l : TieLocus s.Point) (x : s.Point) :
    l.Holds (comparison s.interp s.catalog s.unique) x ↔ Incident (l.locus s) (s.pos x) := by
  have tie (p q : s.Point × s.Point) :
      (comparison s.interp s.catalog s.unique).Congruent p q ↔
        distanceSq (s.pos p.1) (s.pos p.2) = distanceSq (s.pos q.1) (s.pos q.2) := by
    change (¬ less _ _ p q = true) ∧ (¬ less _ _ q p = true) ↔ _
    simp only [less_iff s.interp, not_lt, le_antisymm_iff, Frame.pos, Function.comp_apply, and_comm]
  cases l with
  | circle o r => exact tie (x, o) r
  | bisector a b => exact (tie (x, a) (x, b)).trans bisector_line.symm

/-- Before making a creation, the full scan returns precisely the old common
positions. It charges the first question once per creation and the second
once per creation on the first locus. -/
theorem scanHeld_spec (s : Frame M) (l k : TieLocus s.Point) :
    let C := comparison s.interp s.catalog s.unique
    let run := scanHeld s.catalog C l k
    (∀ z, z ∈ run.1.map s.pos ↔ z ∈ s.domain ∧ Incident (l.locus s) z ∧ Incident (k.locus s) z) ∧
    run.2.length = (heldPoints s.catalog.steps).length +
      ((heldPoints s.catalog.steps).filter (fun x => DifferenceTest.answer C (l.question x))).length := by
  obtain ⟨hits, cost⟩ := scan_spec (comparison s.interp s.catalog s.unique) l k (heldPoints s.catalog.steps)
  refine ⟨?_, cost⟩
  intro z
  constructor
  · rintro hz
    obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hz
    obtain ⟨_, hl, hk⟩ := (hits x).mp hx
    exact ⟨⟨x, rfl⟩, (holds_iff_incident s l x).mp hl, (holds_iff_incident s k x).mp hk⟩
  · rintro ⟨⟨x, rfl⟩, hl, hk⟩
    exact List.mem_map.mpr ⟨x, (hits x).mpr ⟨heldPoints_complete _ x,
      (holds_iff_incident s l x).mpr hl, (holds_iff_incident s k x).mpr hk⟩, rfl⟩

/-- After a finite intersection instruction, its fresh creations occupy exactly
the common positions missed by the pre-construction scan. -/
theorem fresh_iff_missed (s : Frame M) (i : s.Step) (l k : TieLocus s.Point)
    (left : l.locus s = i.left.map s.pos) (right : k.locus s = i.right.map s.pos)
    (x : i.next.Point) :
    let hits := (scanHeld s.catalog (comparison s.interp s.catalog s.unique) l k).1
    (¬ ∃ p, i.out.placed.old p = x) ↔
      x ∈ i.out.placed.points ∧ i.next.pos x ∉ hits.map s.pos := by
  have old : (∃ p, i.out.placed.old p = x) ↔ i.next.pos x ∈ s.domain := by
    constructor
    · rintro ⟨p, rfl⟩
      exact ⟨p, (i.old_pos p).symm⟩
    · rintro ⟨p, hp⟩
      exact ⟨p, i.next.unique ((i.old_pos p).trans hp)⟩
  have scanned := (scanHeld_spec s l k).1 (i.next.pos x)
  have returned : x ∈ i.out.placed.points ↔
      Incident (l.locus s) (i.next.pos x) ∧ Incident (k.locus s) (i.next.pos x) := by
    rw [left, right, ← i.mem_results_iff]
    constructor
    · intro hx; exact List.mem_map.mpr ⟨_, hx, rfl⟩
    · intro h
      obtain ⟨y, hy, eq⟩ := List.mem_map.mp h
      rwa [← i.next.unique eq]
  rw [old]
  constructor
  · intro fresh
    have cases := construct_cases s.catalog i.left i.right i.out i.performed x
    exact ⟨cases.resolve_left (fun h => fresh (old.mp h)), fun h => fresh (scanned.mp h).1⟩
  · rintro ⟨hx, missed⟩ wasOld
    exact missed (scanned.mpr ⟨wasOld, returned.mp hx⟩)

/-- After the specified construction returns its points, the scan recognizes
exactly the common positions. Every such position has an actual returned label. -/
theorem scan_intersection (s : Frame M) (i : s.Step)
    (l k : TieLocus i.next.Point)
    (left : l.locus i.next = i.left.map s.pos) (right : k.locus i.next = i.right.map s.pos) :
    let hits := (scan (comparison i.next.interp i.next.catalog i.next.unique) l k i.out.placed.points).1
    ∀ z, z ∈ hits.map i.next.pos ↔ Incident (l.locus i.next) z ∧ Incident (k.locus i.next) z := by
  intro hits z
  have found := (scan_spec (comparison i.next.interp i.next.catalog i.next.unique)
    l k i.out.placed.points).1
  constructor
  · intro h
    obtain ⟨x, hx, rfl⟩ := List.mem_map.mp h
    have both := ((found x).mp hx).2
    exact ⟨(holds_iff_incident _ _ _).mp both.1, (holds_iff_incident _ _ _).mp both.2⟩
  · intro both
    obtain ⟨x, hx, rfl⟩ := List.mem_map.mp ((i.mem_results_iff z).mpr (by rwa [← left, ← right]))
    exact List.mem_map.mpr ⟨x, (found x).mpr ⟨hx, (holds_iff_incident _ _ _).mpr both.1,
      (holds_iff_incident _ _ _).mpr both.2⟩, rfl⟩

end RelationalCrypto.EvaluationCost

namespace RelationalCrypto.ChordSwing
open Intersections

theorem selection_clock (C : ObserverAxioms.Comparison P) (first second marker : P)
    (forward : Bool) (marks : List Unit) :
    let run := (selectionTree first second marker forward).runWithClock (DifferenceTest.answer C) marks
    (if run.1.1 then first else second) = selectByMarker C first second marker forward ∧
      run.1.2 = [(.less, (first, marker), (second, marker))] ∧ run.2 = Clock.cycle marks :=
  ⟨rfl, rfl, rfl⟩

/-- Either enumeration of the two circle hits gives the requested orientation.
The real interpretation is used only to verify the Axiom 4 answer. -/
theorem selection_of_order (C : ObserverAxioms.Comparison P) (pos : P → Pair ℝ)
    (agrees : ∀ a b c d, C.lt (a,b) (c,d) ↔ distanceSq (pos a) (pos b) < distanceSq (pos c) (pos d))
    (first second marker : P)
    {o y : Pair ℝ} {D len : ℝ} (h : Opening D len) (hy : distanceSq y o = D)
    (left forward : Bool)
    (markerPos : pos marker = applyTurn o y 0 (if left then Real.sqrt (1/3) else -Real.sqrt (1/3)))
    (hits : (pos first = result o y D len left ∧ pos second = result o y D len (!left)) ∨
            (pos second = result o y D len left ∧ pos first = result o y D len (!left))) :
    pos (selectByMarker C first second marker forward) =
      result o y D len (if forward then left else !left) := by
  have order := quarter_comparison h hy left
  dsimp only at order
  have read : C.lt (first, marker) (second, marker) ↔
      distanceSq (pos first) (pos marker) < distanceSq (pos second) (pos marker) :=
    agrees _ _ _ _
  rcases hits with ⟨a, b⟩ | ⟨b, a⟩
  · have yes := read.mpr (by simpa only [a, b, markerPos] using order)
    cases forward <;> simp [selectByMarker, selectionTree, InspectionTree.evaluate, DifferenceTest.answer, yes, a, b]
  · have no : ¬ C.lt (first, marker) (second, marker) := fun lt => (not_lt_of_gt order) (by simpa only [a, b, markerPos] using read.mp lt)
    cases forward <;> simp [selectByMarker, selectionTree, InspectionTree.evaluate, DifferenceTest.answer, no, a, b]

theorem selection_correct (s : Frame M) (first second marker : s.Point)
    {o y : Pair ℝ} {D len : ℝ} (h : Opening D len) (hy : distanceSq y o = D)
    (left forward : Bool)
    (markerPos : s.pos marker = applyTurn o y 0 (if left then Real.sqrt (1/3) else -Real.sqrt (1/3)))
    (hits : (s.pos first = result o y D len left ∧ s.pos second = result o y D len (!left)) ∨
            (s.pos second = result o y D len left ∧ s.pos first = result o y D len (!left))) :
    s.pos (selectByMarker (comparison s.interp s.catalog s.unique) first second marker forward) =
      result o y D len (if forward then left else !left) :=
  selection_of_order _ s.pos (fun _ _ _ _ => less_iff s.interp s.catalog _ _) _ _ _ h hy left forward markerPos hits

private theorem distinctPair_members [DecidableEq P] {xs : List P} {a b : P}
    (pair : distinctPair xs = some (a,b)) : a ∈ xs ∧ b ∈ xs ∧ b ≠ a := by
  cases xs with
  | nil => contradiction
  | cons x xs =>
    cases test : xs.find? (fun y => decide (y ≠ x)) with
    | none => simp only [distinctPair, test, Option.map_none, reduceCtorEq] at pair
    | some y =>
      simp only [distinctPair, test, Option.map_some, Option.some.injEq, Prod.mk.injEq] at pair
      obtain ⟨rfl, rfl⟩ := pair
      exact ⟨List.mem_cons_self, List.mem_cons_of_mem _ (List.mem_of_find?_eq_some test),
        by simpa using List.find?_some test⟩

theorem pair_of_hits [DecidableEq P] (xs : List P) (f : P → Q) (injective : Function.Injective f)
    (a b : Q) (distinct : a ≠ b) (hits : ∀ z, z ∈ xs.map f ↔ z = a ∨ z = b) :
    ∃ p q, distinctPair xs = some (p, q) ∧
      ((f p = a ∧ f q = b) ∨ (f q = a ∧ f p = b)) := by
  obtain ⟨u, hu, hau⟩ := List.mem_map.mp ((hits a).mpr (Or.inl rfl))
  obtain ⟨v, hv, hbv⟩ := List.mem_map.mp ((hits b).mpr (Or.inr rfl))
  cases xs with
  | nil => simp at hu
  | cons p ps =>
    have members (z : P) (hz : z ∈ p :: ps) := (hits (f z)).mp (List.mem_map.mpr ⟨z, hz, rfl⟩)
    cases found : ps.find? (fun z => decide (z ≠ p)) with
    | none =>
      have only (z : P) (hz : z ∈ p :: ps) : z = p := by
        rcases List.mem_cons.mp hz with rfl | mem
        · rfl
        · simpa using List.find?_eq_none.mp found z mem
      exact False.elim (distinct (hau.symm.trans ((congrArg f ((only u hu).trans (only v hv).symm)).trans hbv)))
    | some q =>
      have different : q ≠ p := by simpa using List.find?_some found
      have unequal := injective.ne different
      have hp := members p (by simp)
      have hq := members q (List.mem_cons_of_mem _ (List.mem_of_find?_eq_some found))
      exact ⟨p, q, by simp only [distinctPair, found, Option.map_some], by rcases hp with hp | hp <;> rcases hq with hq | hq <;> aesop⟩

theorem swing_hits {o y : Pair ℝ} {D len : ℝ} (h : Opening D len)
    (hy : distanceSq y o = D) (left : Bool) (z : Pair ℝ) :
    distanceSq z o = D ∧ distanceSq z y = len ↔
      z = result o y D len left ∨ z = result o y D len (!left) := by
  constructor
  · rintro ⟨hc, hs⟩
    have choice := unique_result h hy hc hs
    by_cases same : decide (0 < det (diff y o) (diff z o)) = left
    · exact Or.inl (choice.trans (congrArg (result o y D len) same))
    · exact Or.inr (choice.trans (congrArg (result o y D len) (by cases left <;> simpa using same)))
  · rintro (rfl | rfl) <;> exact ⟨(result_spec h hy _).1, (result_spec h hy _).2.1⟩

theorem swing_separated {o y : Pair ℝ} {D len : ℝ} (h : Opening D len)
    (hy : distanceSq y o = D) (left : Bool) :
    result o y D len left ≠ result o y D len (!left) := by
  intro same
  have strict := quarter_comparison h hy left
  dsimp only at strict
  rw [same] at strict
  exact lt_irrefl _ strict

/-- With a held quarter marker, the run either completes the swing using held
creations or reports a missing endpoint. The trace includes selection exactly
in the first case. -/
theorem selectHeld_swing (s : Frame M) (o base y p q marker : s.Point)
    {D len : ℝ} (h : Opening D len) (radius : distanceSq (s.pos o) (s.pos base) = D)
    (onCircle : distanceSq (s.pos y) (s.pos o) = D) (chord : distanceSq (s.pos p) (s.pos q) = len)
    (left forward : Bool) (mark : s.pos marker = applyTurn (s.pos o) (s.pos y) 0
      (if left then Real.sqrt (1/3) else -Real.sqrt (1/3))) :
    let side := result (s.pos o) (s.pos y) D len
    let C := comparison s.interp s.catalog s.unique
    let l := EvaluationCost.TieLocus.circle o (o, base)
    let k := EvaluationCost.TieLocus.circle y (p, q)
    let run := EvaluationCost.selectHeld s.catalog C l k marker forward
    let held := EvaluationCost.heldPoints s.catalog.steps
    let scanCost := held.length + (held.filter (fun x => DifferenceTest.answer C (l.question x))).length
    (run.1.isSome = true ↔ side left ∈ s.domain ∧ side (!left) ∈ s.domain) ∧
    (∀ w, run.1 = some w → s.pos w = side (if forward then left else !left)) ∧
    run.2.length = scanCost + (if run.1.isSome then 1 else 0) := by
  intro side C l k run held scanCost
  let scan := EvaluationCost.scanHeld s.catalog C l k
  obtain ⟨members, cost⟩ := EvaluationCost.scanHeld_spec s l k
  have hits (z) : z ∈ scan.1.map s.pos ↔ z ∈ s.domain ∧ (z = side left ∨ z = side (!left)) := by
    rw [show z ∈ scan.1.map s.pos ↔ _ from members z]
    change _ ∧ distanceSq z (s.pos o) = _ ∧ distanceSq z (s.pos y) = _ ↔ _
    rw [radius, chord, swing_hits h onCircle left]
  have different := swing_separated h onCircle left
  cases pair : distinctPair scan.1 with
  | none =>
    have miss : ¬ (side left ∈ s.domain ∧ side (!left) ∈ s.domain) := by
      rintro ⟨ha, hb⟩
      have both z : z ∈ scan.1.map s.pos ↔ z = side left ∨ z = side (!left) := by
        rw [hits]; aesop
      obtain ⟨_, _, eq, _⟩ := pair_of_hits _ _ s.unique _ _ different both
      rw [pair] at eq
      contradiction
    have done : run = (none, scan.2) := by
      change distinctPair (EvaluationCost.scanHeld s.catalog C l k).1 = none at pair
      simp [run, EvaluationCost.selectHeld, EvaluationCost.selectScanned, pair, scan]
    simp [done, miss, cost, scan, scanCost, held, C]
  | some ps =>
    obtain ⟨a, b⟩ := ps
    have supplied := distinctPair_members pair
    have ha := (hits (s.pos a)).mp (List.mem_map.mpr ⟨a, supplied.1, rfl⟩)
    have hb := (hits (s.pos b)).mp (List.mem_map.mpr ⟨b, supplied.2.1, rfl⟩)
    have ne := s.unique.ne supplied.2.2
    have positions : (s.pos a = side left ∧ s.pos b = side (!left)) ∨
        (s.pos b = side left ∧ s.pos a = side (!left)) := by
      rcases ha.2 with h | h <;> rcases hb.2 with j | j
      · exact False.elim (ne (j.trans h.symm))
      · exact Or.inl ⟨h, j⟩
      · exact Or.inr ⟨j, h⟩
      · exact False.elim (ne (j.trans h.symm))
    have present : side left ∈ s.domain ∧ side (!left) ∈ s.domain := by
      rcases positions with ⟨a', b'⟩ | ⟨b', a'⟩
      · exact ⟨⟨a, a'⟩, ⟨b, b'⟩⟩
      · exact ⟨⟨b, b'⟩, ⟨a, a'⟩⟩
    have done : run = (some (selectByMarker C a b marker forward),
        scan.2 ++ [(.less, (a, marker), (b, marker))]) := by
      change distinctPair (EvaluationCost.scanHeld s.catalog C l k).1 = some (a, b) at pair
      simp only [run, EvaluationCost.selectHeld, EvaluationCost.selectScanned, scan,
        pair, selectionTree, InspectionTree.run, selectByMarker, InspectionTree.evaluate]
    simp [done, present, selection_correct s a b marker h onCircle left forward mark positions,
      cost, scan, scanCost, held, C, side]

/-- Run the specified two-circle construction, extract its distinct creations
by identity, and use the Axiom 4 branch selector with a held quarter marker. -/
theorem choose_constructed_hit (s : Frame M) (o base y p q marker : s.Point)
    {D len : ℝ} (h : Opening D len) (radius : distanceSq (s.pos o) (s.pos base) = D)
    (onCircle : distanceSq (s.pos y) (s.pos o) = D) (chord : distanceSq (s.pos p) (s.pos q) = len)
    (left forward : Bool) (mark : s.pos marker = applyTurn (s.pos o) (s.pos y) 0
      (if left then Real.sqrt (1/3) else -Real.sqrt (1/3))) :
    ∃ (i : s.Step) (w : i.next.Point),
      i.left = .circle o o base ∧ i.right = .circle y p q ∧
      chooseHit (comparison i.next.interp i.next.catalog i.next.unique) i.out.placed.points
        (i.out.placed.old marker) forward = some w ∧
      i.next.pos w = result (s.pos o) (s.pos y) D len (if forward then left else !left) := by
  have different {a b : Pair ℝ} (positive : 0 < distanceSq a b) : a ≠ b := by
    rintro rfl
    simp [distanceSq, form, diff] at positive
  obtain ⟨i, hl, hr⟩ := (s.can_step (.circle o o base) (.circle y p q)).mpr
    ⟨different (radius.trans_gt h.components.1), different (chord.trans_gt h.positive),
      Or.inl (different (onCircle.trans_gt h.components.1))⟩
  let side := result (s.pos o) (s.pos y) D len
  have hits (z : Pair ℝ) : z ∈ i.out.placed.points.map i.next.pos ↔ z = side left ∨ z = side (!left) := by
    rw [i.mem_results_iff, hl, hr]
    change distanceSq z (s.pos o) = _ ∧ distanceSq z (s.pos y) = _ ↔ _
    rw [radius, chord]
    exact swing_hits h onCircle left z
  have ne := swing_separated h onCircle left
  obtain ⟨a, b, pair, positions⟩ := pair_of_hits _ i.next.pos i.next.unique _ _ ne hits
  refine ⟨i, _, hl, hr, ?_, selection_correct i.next a b _ h onCircle left forward
    ((i.old_pos marker).trans mark) positions⟩
  simp [chooseHit, pair]

open EvaluationCost

/-- Same signed swing and same four public creations. Testing the base circle
first costs eight inspections; testing the chord circle first costs seven.
The setup assumptions specify just the public orientation of §5.3. -/
theorem publicBaseSwing_cost (s : Frame M) (o b f back : s.Point)
    (positive : 0 < distanceSq (s.pos b) (s.pos o))
    (onCircle : distanceSq (s.pos f) (s.pos o) = distanceSq (s.pos b) (s.pos o))
    (quarter : distanceSq (s.pos f) (s.pos b) = distanceSq (s.pos f) (opposite (s.pos o) (s.pos b)))
    (antipode : s.pos back = opposite (s.pos o) (s.pos f)) (baseCircleFirst forward : Bool) :
    let C := comparison s.interp s.catalog s.unique
    let run := publicBaseSwing C o b f back baseCircleFirst forward
    run.1 = some (if forward then f else back) ∧ run.2.length = (if baseCircleFirst then 8 else 7) ∧
      ∀ w, Incident (.circle (s.pos o) (s.pos o) (s.pos b)) w ∧
          Incident (.circle (s.pos b) (s.pos b) (s.pos f)) w ↔ w = s.pos f ∨ w = s.pos back := by
  intro C run
  let D := distanceSq (s.pos b) (s.pos o)
  let left := decide (0 < det (diff (s.pos b) (s.pos o)) (diff (s.pos f) (s.pos o)))
  have orient := reference_quarter _ _ _ positive onCircle quarter
  have turn : s.pos f = applyTurn (s.pos o) (s.pos b) 0
      (if left then Real.sqrt (1/3) else -Real.sqrt (1/3)) := by simpa [left] using orient
  have opening : Opening D (2*D) := ⟨by dsimp [D]; linarith, by dsimp [D]; linarith⟩
  have zero : cosine D (2*D) = 0 := by simp [cosine, show D ≠ 0 from positive.ne']
  let side := result (s.pos o) (s.pos b) D (2*D)
  have fPos : s.pos f = side left := by simpa [side, result, transverse, zero] using turn
  have backPos : s.pos back = side (!left) := by
    rw [antipode, turn]
    cases left <;> simp [opposite, side, result, transverse, zero, compose]
  have radiusChord := result_spec opening (o := s.pos o) (y := s.pos b) rfl left
  have backChord := result_spec opening (o := s.pos o) (y := s.pos b) rfl (!left)
  change distanceSq (side left) _ = D ∧ distanceSq (side left) _ = 2*D ∧ _ at radiusChord
  change distanceSq (side (!left)) _ = D ∧ distanceSq (side (!left)) _ = 2*D ∧ _ at backChord
  rw [← fPos] at radiusChord
  rw [← backPos] at backChord
  have swap (a b : Pair ℝ) : distanceSq a b = distanceSq b a := by dsimp [distanceSq,diff,form]; ring
  have db : distanceSq (s.pos o) (s.pos b) = D := swap _ _
  have openingSq : distanceSq (s.pos b) (s.pos f) = 2*D := (swap _ _).trans radiusChord.2.1
  have self (x : Pair ℝ) : distanceSq x x = 0 := by simp [distanceSq,diff,form]
  have hits (w : Pair ℝ) : Incident (.circle (s.pos o) (s.pos o) (s.pos b)) w ∧
      Incident (.circle (s.pos b) (s.pos b) (s.pos f)) w ↔ w = s.pos f ∨ w = s.pos back := by
    change distanceSq w _ = _ ∧ distanceSq w _ = _ ↔ _
    rw [db, openingSq, swing_hits opening rfl left, fPos, backPos]
  have different : back ≠ f := fun h => swing_separated opening rfl left
    (fPos.symm.trans ((congrArg s.pos h.symm).trans backPos))
  let l := TieLocus.circle o (o,b)
  let k := TieLocus.circle b (b,f)
  have question (x center p q : s.Point) : DifferenceTest.answer C ((TieLocus.circle center (p,q)).question x)
      = decide (distanceSq (s.pos x) (s.pos center) = distanceSq (s.pos p) (s.pos q)) := by
    apply Bool.eq_iff_iff.mpr
    rw [decide_eq_true_eq]
    exact (answer_locus C _ _).trans (holds_iff_incident s _ _)
  have Dpos : 0 < D := positive
  have answers : DifferenceTest.answer C (l.question o) = false ∧ DifferenceTest.answer C (l.question b) = true ∧
      DifferenceTest.answer C (l.question f) = true ∧ DifferenceTest.answer C (l.question back) = true ∧
      DifferenceTest.answer C (k.question o) = false ∧ DifferenceTest.answer C (k.question b) = false ∧
      DifferenceTest.answer C (k.question f) = true ∧ DifferenceTest.answer C (k.question back) = true := by
    simp only [l,k,question,decide_eq_false_iff_not,decide_eq_true_eq,db,self,openingSq,
      radiusChord.1,radiusChord.2.1,backChord.1,backChord.2.1]
    exact ⟨Dpos.ne, rfl, trivial, trivial, by linarith only [Dpos], by linarith only [Dpos], trivial, trivial⟩
  obtain ⟨lo,lb,lf,la,ko,kb,kf,ka⟩ := answers
  have choose : DifferenceTest.answer C (.less, (f,f), (back,f)) = true := by
    have eqv := (less_iff s.interp s.catalog (f,f) (back,f)).mpr
      (by change distanceSq (s.pos f) (s.pos f) < distanceSq (s.pos back) (s.pos f)
          rw [self]; exact dir_pos (s.unique.ne different).symm)
    exact @decide_eq_true _ (C.decidableLt _ _) eqv
  have runEq : run = selectScanned C (if baseCircleFirst then scan C l k [o,b,f,back] else scan C k l [o,b,f,back]) f forward := rfl
  rw [runEq]
  refine ⟨?_, ?_, hits⟩ <;>
    cases baseCircleFirst <;> cases forward <;>
    simp [selectScanned, scan, scanWith, checkBoth, InspectionTree.run, lo,lb,lf,la,ko,kb,kf,ka,
      distinctPair, different, selectionTree, choose]

end RelationalCrypto.ChordSwing
