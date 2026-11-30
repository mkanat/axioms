import RelationalCrypto.Observer.PlaneRuler
import RelationalCrypto.Models.PositionRecord
import RelationalSpace.Constructible.IncidenceTestsModel
import RelationalSpace.Constructible.PlaneConstructions
import RelationalCrypto.Bisection

open RelationalSpace

namespace RelationalCrypto.Bisection
open Intersections QuadraticTower Ruler
variable {M N C : Type} {A : Arithmetic C}

theorem placeEndpoints_spec (I : Interpretation A) (s : Catalog M (Pair C))
    (valid : Function.Injective (coords I ∘ s.address)) (steps : List N)
    (f : Ruler.Point steps → Pair C) :
    let out := placeEndpoints A s steps f
    Function.Injective (coords I ∘ out.stage.address) ∧
      (∀ p, coords I (out.stage.address (out.old p)) = coords I (s.address p)) ∧
      ∀ p, coords I (out.stage.address (out.ruler p)) = coords I (f p) := by
  induction steps with
  | nil =>
    obtain ⟨v, old, atPoint⟩ := Catalog.insert_spec (coords I) (same A) (same_iff I) s (f ()) valid
    exact ⟨v, old, fun p => by cases p; exact atPoint⟩
  | cons mark steps ih =>
    let earlier := placeEndpoints A s steps (fun p => f (some p))
    obtain ⟨v, old, atPoint⟩ := ih (fun p => f (some p))
    obtain ⟨v', old', atNew⟩ := Catalog.insert_spec (coords I) (same A) (same_iff I) earlier.stage (f none) v
    refine ⟨v', fun p => (old' _).trans (old p), ?_⟩
    rintro (_ | p)
    · exact atNew
    · exact (old' _).trans (atPoint p)

theorem placeRuler_spec (s : Frame M) (o u : s.Point) (g : Grid N) :
    let out := placeRuler s.ops s.catalog o u g
    Function.Injective (coords s.interp ∘ out.stage.address) ∧
      (∀ p, coords s.interp (out.stage.address (out.old p)) = s.pos p) ∧
      ∀ p, coords s.interp (out.stage.address (out.ruler p)) =
        along (s.pos o) (diff (s.pos u) (s.pos o)) (g.value p) := by
  obtain ⟨v, old, atPoint⟩ := placeEndpoints_spec s.interp s.catalog s.unique g.steps
    (fun p => atParameter s.ops (s.catalog.address o) (delta s.ops (s.catalog.address u) (s.catalog.address o))
      (Communication.readMarks s.ops (((RatioPlane.Stage.fromGrid g).address p).1)))
  refine ⟨v, old, fun p => (atPoint p).trans ?_⟩
  have record := congrArg Prod.fst (RatioPlane.Stage.fromGrid_coords g p)
  change (((RatioPlane.Stage.fromGrid g).address p).1).value = g.value p at record
  simp only [coords_at, coords_delta, Communication.readMarks_val, record, Frame.pos, Function.comp_apply]

noncomputable def frameDistance (s : Frame M) (a b : s.Point) :=
  dist (euclidean (s.pos a)) (euclidean (s.pos b))

private theorem frameDistance_pos (s : Frame M) {a b : s.Point} (h : a ≠ b) :
    0 < frameDistance s a b :=
  dist_pos.mpr fun eq => h (s.unique (euclidean_injective eq))

private theorem dist_along (p q : Pair ℝ) (t r : ℝ) :
    dist (euclidean (along p (diff q p) t)) (euclidean (along p (diff q p) r)) =
      |t-r| * dist (euclidean p) (euclidean q) := by
  apply (sq_eq_sq₀ dist_nonneg (mul_nonneg (abs_nonneg _) dist_nonneg)).mp
  rw [mul_pow, sq_abs, euclidean_dist_sq, euclidean_dist_sq]
  unfold distanceSq along form diff
  ring

/-- Both endpoints of the copied tolerance are new creations, and their
difference ties the chosen segment, in the presence of any prior catalog. -/
theorem copyTolerance_spec (s : Frame M) {a b : s.Point} (positive : a ≠ b) :
    let out := copyTolerance s.ops s.catalog a b
    Function.Injective (coords s.interp ∘ out.stage.address) ∧
      (∀ p, coords s.interp (out.stage.address (out.old p)) = s.pos p) ∧
      (∀ p, out.start ≠ out.old p ∧ out.finish ≠ out.old p) ∧ out.start ≠ out.finish ∧
      equal s.ops out.stage (out.start,out.finish) (out.old a,out.old b) = true := by
  let d := delta s.ops (s.catalog.address b) (s.catalog.address a)
  let score (p : Pair ℝ) := (coords s.interp d).1*p.1 + (coords s.interp d).2*p.2
  let record (p : s.Point) := scoreAlong s.ops d (s.catalog.address p)
  let edge := furthest s.ops s.catalog.steps record
  let step (p : Pair s.Coeff) := atParameter s.ops p d s.ops.one
  let x := step (s.catalog.address edge)
  let y := step x
  let first := s.catalog.insert (same s.ops) x
  have dot (p : s.Point) : s.interp.val (record p) = score (s.pos p) := by
    simp [record, scoreAlong, score, Frame.pos, coords, s.interp.add, s.interp.mul]
  have maxScore (p : s.Point) : score (s.pos p) ≤ score (s.pos edge) := by
    rw [← dot, ← dot]
    apply furthest_maximal s.ops (fun v w => s.interp.val v ≤ s.interp.val w) (fun _ => le_rfl) (fun h k => h.trans k)
    intro v w
    split <;> rename_i h
    · have pos := (s.interp.pos _).mp h
      rw [sub, s.interp.add, s.interp.neg] at pos
      linarith
    · rw [s.interp.pos, sub, s.interp.add, s.interp.neg] at h
      linarith
  have nonzeroDir : coords s.interp d ≠ (0,0) := by
    rw [show coords s.interp d = diff (s.pos b) (s.pos a) from coords_delta _ _ _]
    exact fun eq => positive (s.unique ((diff_zero_iff _ _).mp eq)).symm
  have positiveSq : 0 < (coords s.interp d).1^2 + (coords s.interp d).2^2 := by
    by_contra! nonpos
    apply nonzeroDir
    exact Prod.ext (by nlinarith [sq_nonneg (coords s.interp d).2]) (by nlinarith [sq_nonneg (coords s.interp d).1])
  have advances (p : Pair s.Coeff) : score (coords s.interp p) < score (coords s.interp (step p)) := by
    dsimp only [step]
    rw [coords_at, s.interp.one]
    dsimp [score, along]
    nlinarith only [positiveSq]
  have pastX (p : s.Point) := (maxScore p).trans_lt (advances (s.catalog.address edge))
  have pastY := advances x
  obtain ⟨valid, old, created⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) s.catalog x s.unique
  obtain ⟨valid', old', created'⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) first.stage y valid
  let out := copyTolerance s.ops s.catalog a b
  have oldPos (p : s.Point) : coords s.interp (out.stage.address (out.old p)) = s.pos p := (old' _).trans (old p)
  have startPos : coords s.interp (out.stage.address out.start) = coords s.interp x := (old' _).trans created
  have endPos : coords s.interp (out.stage.address out.finish) = coords s.interp y := created'
  refine ⟨valid', oldPos, ?_, ?_, ?_⟩
  · intro p
    constructor
    · intro eq
      exact (pastX p).ne ((congrArg score ((oldPos p).symm.trans (eq ▸ startPos))))
    · intro eq
      exact ((pastX p).trans pastY).ne (congrArg score ((oldPos p).symm.trans (eq ▸ endPos)))
  · intro eq
    exact pastY.ne (congrArg score (startPos.symm.trans (eq ▸ endPos)))
  · change equal s.ops out.stage _ _ = true
    rw [equal_iff s.interp]
    rw [startPos, endPos, oldPos, oldPos]
    change distanceSq (coords s.interp x) (coords s.interp (step x)) = _
    rw [show coords s.interp (step x) = along (coords s.interp x) (diff (s.pos b) (s.pos a)) 1 by
      simp [step, d, Frame.pos, s.interp.one]]
    dsimp [distanceSq, form, along, diff]
    ring

theorem planeSmall_iff (s : Frame M) {o u : s.Point} (unit : o ≠ u) (a b : s.Point)
    (br : Bracket N) :
    planeSmall s.ops s.catalog o u a b br = true ↔
      ((|br.coords.1 - br.coords.2| : ℚ) : ℝ) < frameDistance s a b / frameDistance s o u := by
  let out := placeRuler s.ops s.catalog o u br.grid
  obtain ⟨valid, old, ends⟩ := placeRuler_spec s o u br.grid
  let world : Frame M := ⟨s.Coeff, s.ops, s.interp, out.stage, valid⟩
  change less world.ops world.catalog (out.ruler br.lo, out.ruler br.hi) (out.old a, out.old b) = true ↔ _
  rw [world.less_iff_dist]
  change dist (euclidean (coords s.interp (out.stage.address (out.ruler br.lo))))
      (euclidean (coords s.interp (out.stage.address (out.ruler br.hi)))) <
    dist (euclidean (coords s.interp (out.stage.address (out.old a))))
      (euclidean (coords s.interp (out.stage.address (out.old b)))) ↔ _
  rw [ends, ends, old, old, dist_along, lt_div_iff₀ (frameDistance_pos s unit)]
  simp [Bracket.coords, frameDistance]

/-- Given a side query at created endpoints, terminate on the first bracket
strictly shorter than the created plane segment. The least halving count uses
the actual unit of this line, including when the two lengths are incommensurable. -/
theorem localize_plane_segment (s : Frame M) {o u a b : s.Point} (unit : o ≠ u) (tolerance : a ≠ b)
    (ask : Query N) {x : ℝ} (correct : AnswersFor ask x) (br : Bracket N) (valid : br.grid.Valid)
    (start : (br.coords.1 : ℝ) ≤ x ∧ x ≤ (br.coords.2 : ℝ)) :
    let small := planeSmall s.ops s.catalog o u a b
    let size := frameDistance s a b / frameDistance s o u
    ∃ out log, bisectUntil ask small br = some (out,log) ∧ out.grid.Valid ∧
      (out.coords.1 : ℝ) ≤ x ∧ x ≤ (out.coords.2 : ℝ) ∧ small out = true ∧
      ((|out.coords.1 - out.coords.2| : ℚ) : ℝ) < size ∧
      |out.coords.1 - out.coords.2| = |br.coords.1 - br.coords.2| / 2^log.length ∧
      ∀ k : ℕ, ((|br.coords.1 - br.coords.2| : ℚ) : ℝ) / 2^k < size → log.length ≤ k :=
  bisect_localizes ask correct _ (fun _ => _) (fun t _ => planeSmall_iff s unit a b t)
    (fun _ _ => rfl) br valid (div_pos (frameDistance_pos s tolerance) (frameDistance_pos s unit)) start

/-- The two ordered known pairs fix the direction of an injective law
preserving betweenness on its own domain. -/
theorem ordered_by_known_pair {D : Type} [LinearOrder D] {T : D → ℝ} (inj : Function.Injective T)
    (between : ∀ a b c, c ∈ Set.uIcc a b → T c ∈ Set.uIcc (T a) (T b))
    {a b : D} (ab : a < b) (images : T a < T b) : StrictMono T := by
  rcases Set.monotone_or_antitone_iff_uIcc.mpr between with up | down
  · exact up.strictMono_of_injective inj
  · exact (images.not_ge (down ab.le)).elim

/-- The two supplied output positions are measured along the line through
the known images. They may be outside the interval between those images. -/
structure PlaneReading.Outputs (r : PlaneReading M) (image target : ℝ) where
  interp : Interpretation r.ops
  distinct : coords interp (r.catalog.address r.second) ≠ coords interp (r.catalog.address r.first)
  image_at : coords interp (r.catalog.address r.image) =
    directedPoint (coords interp (r.catalog.address r.first)) (coords interp (r.catalog.address r.second)) image
  target_at : coords interp (r.catalog.address r.target) =
    directedPoint (coords interp (r.catalog.address r.first)) (coords interp (r.catalog.address r.second)) target

theorem PlaneReading.left_iff (r : PlaneReading M) {image target : ℝ} (h : r.Outputs image target) :
    r.left = true ↔ target ≤ image := by
  simp only [PlaneReading.left, Bool.not_eq_true', Bool.eq_false_iff]
  rw [ne_eq, h.interp.pos, sub, h.interp.add,
    h.interp.neg, scaleFactor_val h.interp _ _ _ h.distinct _ h.target_at,
    scaleFactor_val h.interp _ _ _ h.distinct _ h.image_at]
  rw [not_lt]
  constructor <;> intro hle <;> linarith

theorem PlaneReading.hit_iff (r : PlaneReading M) {image target : ℝ} (h : r.Outputs image target)
    (unique : Function.Injective (coords h.interp ∘ r.catalog.address)) :
    r.hit = true ↔ image = target := by
  rw [PlaneReading.hit, decide_eq_true_eq]
  constructor
  · intro eq
    let parameter (p : r.catalog.Point) := scaleFactor r.ops (r.catalog.address r.first)
      (r.catalog.address r.second) (r.catalog.address p)
    calc
      image = h.interp.val (parameter r.image) := (scaleFactor_val h.interp _ _ _ h.distinct _ h.image_at).symm
      _ = h.interp.val (parameter r.target) := by rw [eq]
      _ = target := scaleFactor_val h.interp _ _ _ h.distinct _ h.target_at
  · intro eq
    apply unique
    exact h.image_at.trans (eq ▸ h.target_at.symm)

/-- Interpret the response only for constructible inputs. The real coordinate
belongs to the proof of the observer's order test. -/
theorem askPlane_correct (s : Frame M) (o u : s.Point)
    (oracle : (stage : Catalog M (Pair s.Coeff)) → stage.Point → PlaneReading M)
    {D : Set ℝ} {T : D → ℝ} (order : StrictMono T) (x : D)
    (onLine : ∀ (g : Grid N) (p : g.Point), (g.value p : ℝ) ∈ D)
    (outputs : ∀ g p, let out := placeRuler s.ops s.catalog o u g
      Nonempty ((oracle out.stage (out.ruler p)).Outputs (T ⟨g.value p,onLine g p⟩) (T x))) :
    AnswersFor (askPlane (N := N) s.ops s.catalog o u oracle) x := by
  intro g p
  obtain ⟨received⟩ := outputs g p
  exact (PlaneReading.left_iff _ received).trans order.le_iff_le

/-- The complete sweep of outward probes and midpoint queries. A law has to
give the prescribed responses only on its constructible line domain. Its
known input and output pairs orient the two parameterizations. -/
theorem search_plane (s : Frame M) {o u a b : s.Point} (unit : o ≠ u) (tolerance : a ≠ b)
    (oracle : (stage : Catalog M (Pair s.Coeff)) → stage.Point → PlaneReading M)
    {D : Set ℝ} {T : D → ℝ} (inj : Function.Injective T)
    (preserves : ∀ i j k, k ∈ Set.uIcc i j → T k ∈ Set.uIcc (T i) (T j))
    {first second : D} (orientation : first < second) (images : T first < T second)
    (x : D) (onLine : ∀ (g : Grid N) (p : g.Point), (g.value p : ℝ) ∈ D)
    (outputs : ∀ g p, let out := placeRuler s.ops s.catalog o u g
      Nonempty ((oracle out.stage (out.ruler p)).Outputs (T ⟨g.value p,onLine g p⟩) (T x)))
    (start : Bracket N) (valid : start.grid.Valid) (ordered : start.coords.1 < start.coords.2) :
    let ask := askPlane (N := N) s.ops s.catalog o u oracle
    let small := planeSmall s.ops s.catalog o u a b
    let size := frameDistance s a b / frameDistance s o u
    ∃ br probes out halves, seek ask start = some (br, probes) ∧
      bisectUntil ask small br = some (out, halves) ∧
      (out.coords.1 : ℝ) ≤ x.val ∧ x.val ≤ (out.coords.2 : ℝ) ∧ small out = true ∧
      ∀ k : ℕ, ((|br.coords.1 - br.coords.2| : ℚ) : ℝ) / 2^k < size → halves.length ≤ k := by
  let ask := askPlane (N := N) s.ops s.catalog o u oracle
  have correct := askPlane_correct s o u oracle (ordered_by_known_pair inj preserves orientation images) x onLine outputs
  obtain ⟨br, probes, found, v, left, right, _⟩ := seek_brackets ask correct start valid ordered
  obtain ⟨out, halves, ran, _, lo, hi, small, _, _, count⟩ :=
    localize_plane_segment s unit tolerance ask correct br v ⟨left, right⟩
  exact ⟨br, probes, out, halves, found, ran, lo, hi, small, count⟩

/-- Parameters of the actual constructible line, in the unit determined by
two created endpoints. This domain is used only to state correctness. -/
def lineParameters (s : Frame M) (o u : s.Point) : Set ℝ :=
  {t | directedPoint (s.pos o) (s.pos u) t ∈ generated s.domain}

theorem grid_on_constructible_line (s : Frame M) (o u : s.Point) (g : Grid N) (p : g.Point) :
    (g.value p : ℝ) ∈ lineParameters s o u :=
  rational_ruler_mem (generated_closed s.domain) (s.asGenerated o).property (s.asGenerated u).property _

/-- Bisection on the least intersection closure needs only oracle responses
on that line, even for a target or tolerance incommensurable with its unit. -/
theorem search_constructible_line (s : Frame M) {o u a b : s.Point} (unit : o ≠ u) (tolerance : a ≠ b)
    (oracle : (stage : Catalog M (Pair s.Coeff)) → stage.Point → PlaneReading M)
    {T : lineParameters s o u → ℝ} (inj : Function.Injective T)
    (preserves : ∀ i j k, k ∈ Set.uIcc i j → T k ∈ Set.uIcc (T i) (T j))
    {first second : lineParameters s o u} (orientation : first < second) (images : T first < T second)
    (x : lineParameters s o u)
    (outputs : ∀ (g : Grid N) p, let out := placeRuler s.ops s.catalog o u g
      Nonempty ((oracle out.stage (out.ruler p)).Outputs (T ⟨g.value p,grid_on_constructible_line s o u g p⟩) (T x)))
    (start : Bracket N) (valid : start.grid.Valid) (ordered : start.coords.1 < start.coords.2) :
    let ask := askPlane (N := N) s.ops s.catalog o u oracle
    let small := planeSmall s.ops s.catalog o u a b
    let size := frameDistance s a b / frameDistance s o u
    ∃ br probes out halves, seek ask start = some (br, probes) ∧
      bisectUntil ask small br = some (out, halves) ∧
      (out.coords.1 : ℝ) ≤ x.val ∧ x.val ≤ (out.coords.2 : ℝ) ∧ small out = true ∧
      ∀ k : ℕ, ((|br.coords.1 - br.coords.2| : ℚ) : ℝ) / 2^k < size → halves.length ≤ k :=
  search_plane s unit tolerance oracle inj preserves orientation images x (grid_on_constructible_line s o u)
    outputs start valid ordered

end RelationalCrypto.Bisection
