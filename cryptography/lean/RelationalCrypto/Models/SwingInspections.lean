import RelationalCrypto.EvaluationCost
import RelationalCrypto.Observer.Clock
import RelationalCrypto.Observer.IntersectionScan
import RelationalCrypto.Observer.SwingSelection
import RelationalCrypto.Models.QuarterMarker

/-! Execution of the signed swing's final comparison on held creations. -/

open RelationalSpace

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
  | nil => simp [scan]
  | cons x xs ih =>
    obtain ⟨hit, questions⟩ := checkBoth_spec C l k x
    obtain ⟨members, count⟩ := ih
    dsimp only at hit questions members count ⊢
    constructor
    · intro y
      cases h : ((checkBoth l k x).run (DifferenceTest.answer C)).1
      · simp only [scan, h, Bool.false_eq_true, ite_false, members, List.mem_cons]
        have miss : ¬ (l.Holds C x ∧ k.Holds C x) := fun yes => Bool.noConfusion (h.symm.trans (hit.mpr yes))
        aesop
      · simp only [scan, h, ite_true, List.mem_cons, members]
        have both := hit.mp h
        aesop
    · simp only [scan, List.length_append, questions, count, List.length_cons, List.filter_cons]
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
open EvaluationCost Intersections

theorem selection_clock (C : ObserverAxioms.Comparison P) (first second marker : P)
    (forward : Bool) (marks : List Unit) :
    let run := (selectionTree first second marker forward).runWithClock (DifferenceTest.answer C) marks
    (if run.1.1 then first else second) = selectByMarker C first second marker forward ∧
      run.1.2 = [(.less, (first, marker), (second, marker))] ∧ run.2 = Clock.cycle marks :=
  ⟨rfl, rfl, rfl⟩

/-- Either enumeration of the two circle hits gives the requested orientation.
The real interpretation is used only to verify the Axiom 4 answer. -/
theorem selection_correct (s : Frame M) (first second marker : s.Point)
    {o y : Pair ℝ} {D len : ℝ} (h : Opening D len) (hy : distanceSq y o = D)
    (left forward : Bool)
    (markerPos : s.pos marker = applyTurn o y 0 (if left then Real.sqrt (1/3) else -Real.sqrt (1/3)))
    (hits : (s.pos first = result o y D len left ∧ s.pos second = result o y D len (!left)) ∨
            (s.pos second = result o y D len left ∧ s.pos first = result o y D len (!left))) :
    s.pos (selectByMarker (comparison s.interp s.catalog s.unique) first second marker forward) =
      result o y D len (if forward then left else !left) := by
  have order := quarter_comparison h hy left
  dsimp only at order
  have read : (comparison s.interp s.catalog s.unique).lt (first, marker) (second, marker) ↔
      distanceSq (s.pos first) (s.pos marker) < distanceSq (s.pos second) (s.pos marker) :=
    less_iff s.interp s.catalog _ _
  rcases hits with ⟨a, b⟩ | ⟨b, a⟩
  · have yes := read.mpr (by simpa only [a, b, markerPos] using order)
    cases forward <;> simp [selectByMarker, selectionTree, InspectionTree.evaluate, DifferenceTest.answer, yes, a, b]
  · have no : ¬ (comparison s.interp s.catalog s.unique).lt (first, marker) (second, marker) := fun lt => (not_lt_of_gt order) (by simpa only [a, b, markerPos] using read.mp lt)
    cases forward <;> simp [selectByMarker, selectionTree, InspectionTree.evaluate, DifferenceTest.answer, no, a, b]

private theorem pair_of_hits [DecidableEq P] (xs : List P) (f : P → Q) (injective : Function.Injective f)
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
    constructor
    · rintro ⟨hc, hs⟩
      have choice := unique_result h onCircle hc hs
      by_cases same : decide (0 < det (diff (s.pos y) (s.pos o)) (diff z (s.pos o))) = left
      · exact Or.inl (choice.trans (congrArg side same))
      · exact Or.inr (choice.trans (congrArg side (by cases left <;> simpa using same)))
    · rintro (rfl | rfl) <;> exact ⟨(result_spec h onCircle _).1, (result_spec h onCircle _).2.1⟩
  have ne : side left ≠ side (!left) := by
    intro same
    have strict := quarter_comparison h onCircle left
    dsimp only at strict
    change distanceSq (side left) _ < distanceSq (side (!left)) _ at strict
    rw [same] at strict
    exact (lt_irrefl _ strict)
  obtain ⟨a, b, pair, positions⟩ := pair_of_hits _ i.next.pos i.next.unique _ _ ne hits
  refine ⟨i, _, hl, hr, ?_, selection_correct i.next a b _ h onCircle left forward
    ((i.old_pos marker).trans mark) positions⟩
  simp [chooseHit, pair]

end RelationalCrypto.ChordSwing
