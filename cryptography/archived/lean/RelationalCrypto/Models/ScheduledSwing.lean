import RelationalCrypto.Observer.ScheduledSwing
import RelationalCrypto.Models.PreparedSwing

/-! Execute all three branches of the compass schedule on a finite stock. -/
open RelationalSpace RelationalTime

namespace RelationalCrypto.ChordSwing.Scheduled
open Intersections EvaluationCost

/-- One equality inspection per point, and one more for each point surviving
the first test. The final strict selection is charged only on success. -/
theorem scan_accounting [DecidableEq P] (C : ObserverAxioms.Comparison P) (stock : List P) (plan : Plan P) :
    let run := plan.run C stock
    run.questions.length =
      (run.scans.map fun l => stock.length + (stock.filter (fun x => DifferenceTest.answer C (l.question x))).length).sum +
      (if run.point.isSome then 1 else 0) := by
  induction plan with
  | select => rfl
  | pair l k use ih =>
    obtain ⟨_,cost⟩ := scan_spec C l k stock
    cases seen : distinctPair (scan C l k stock).1 with
    | none => simpa [Plan.run,Plan.runWith,seen] using cost
    | some pq =>
      obtain ⟨u,v⟩ := pq
      have later := ih u v
      dsimp only at later cost
      simp only [Plan.run,Plan.runWith,seen,List.length_append,List.map_cons,List.sum_cons,cost,later,Nat.add_assoc]

/-- Each scan asks at least one and at most two questions per held point. -/
theorem scan_bounds (C : ObserverAxioms.Comparison P) (stock : List P) (scans : List (TieLocus P)) :
    let work := (scans.map fun l => stock.length +
      (stock.filter (fun x => DifferenceTest.answer C (l.question x))).length).sum
    scans.length * stock.length ≤ work ∧ work ≤ scans.length * (2 * stock.length) := by
  induction scans with
  | nil => simp
  | cons l rest ih =>
    dsimp only at ih
    have limit := List.length_filter_le (fun x => DifferenceTest.answer C (l.question x)) stock
    simp only [two_mul] at *
    simp only [List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul]
    omega

/-- On this implementation, knowing the final stock size and the completed
reading's cost suffices to recognize a base start whenever the stock is nonempty. -/
theorem base_iff_count [DecidableEq P] (C : ObserverAxioms.Comparison P) (stock : List P) (plan : Plan P)
    (present : 0 < stock.length) (base anti : Prop) [Decidable base] [Decidable anti]
    (success : (plan.run C stock).point.isSome) (scans : (plan.run C stock).scans.length =
      (if base then 1 else if anti then 3 else 4)) :
    (plan.run C stock).questions.length ≤ 2 * stock.length + 1 ↔ base := by
  have cost := scan_accounting C stock plan
  dsimp only at cost
  rw [success] at cost
  simp only [ite_true] at cost
  have bounds := scan_bounds C stock (plan.run C stock).scans
  dsimp only at bounds
  rw [scans] at bounds
  by_cases atBase : base
  · simp only [ite_eq_left atBase,one_mul] at bounds
    exact ⟨fun _ => atBase,fun _ => by omega⟩
  · simp only [ite_eq_right atBase] at bounds
    constructor
    · intro small
      by_cases atOpposite : anti
      · simp only [ite_eq_left atOpposite] at bounds; omega
      · simp only [ite_eq_right atOpposite] at bounds; omega
    · exact fun h => (atBase h).elim

private theorem read_pair (s : Frame M) (stock : List s.Point) (l k : TieLocus s.Point) {a b : Pair ℝ}
    (ha : a ∈ stock.map s.pos) (hb : b ∈ stock.map s.pos) (different : a ≠ b)
    (both : ∀ z, Incident (l.locus s) z ∧ Incident (k.locus s) z ↔ z = a ∨ z = b) :
    let C := comparison s.interp s.catalog s.unique
    ∃ u v, distinctPair (scan C l k stock).1 = some (u,v) ∧
      ((s.pos u = a ∧ s.pos v = b) ∨ (s.pos v = a ∧ s.pos u = b)) := by
  intro C
  apply pair_of_hits _ _ s.unique _ _ different
  intro z
  have hit := (scan_spec C l k stock).1
  constructor
  · rintro hz
    obtain ⟨p,found,rfl⟩ := List.mem_map.mp hz
    obtain ⟨_,hl,hk⟩ := (hit p).mp found
    exact (both _).mp ⟨(holds_iff_incident s l p).mp hl,(holds_iff_incident s k p).mp hk⟩
  · intro which
    obtain ⟨p,old,rfl⟩ := List.mem_map.mp (which.elim (fun eq => eq ▸ ha) (fun eq => eq ▸ hb))
    obtain ⟨hl,hk⟩ := (both _).mpr which
    exact List.mem_map.mpr ⟨p,(hit p).mpr ⟨old,(holds_iff_incident s l p).mpr hl,
      (holds_iff_incident s k p).mpr hk⟩,rfl⟩

private theorem swap (a b : Pair ℝ) : distanceSq a b = distanceSq b a := by
  dsimp [distanceSq,diff,form]; ring

private theorem tips (b y : Pair ℝ) (ne : b ≠ y) :
    firstTip b y ≠ secondTip b y ∧ ∀ z, distanceSq z b = distanceSq b y ∧ distanceSq z y = distanceSq b y ↔
      z = firstTip b y ∨ z = secondTip b y := by
  constructor
  · intro eq
    apply tip_off_line ne
    have half : det (diff y b) (diff (firstTip b y) b) = -det (diff y b) (diff (secondTip b y) b) := by
      dsimp [firstTip,secondTip,det,diff]; ring
    rw [← eq] at half
    linarith
  · intro z
    constructor
    · rintro ⟨h,k⟩
      have atTip := Similarity.equilateral_oriented b y z ne h k
      split at atTip <;> first | exact Or.inl atTip | exact Or.inr atTip
    · rintro (rfl | rfl) <;> constructor <;> dsimp [firstTip,secondTip,distanceSq,diff,form] <;> ring

/-- The two endpoint positions of the perpendicular bisector diameter. -/
private noncomputable def diameter (o b y : Pair ℝ) (positive : Bool) :=
  let n := perpendicular (diff y b)
  let t := Real.sqrt (distanceSq b o / form n)
  along o n (if positive then t else -t)

private theorem base_and_mirror {o b f back y : Pair ℝ} (ref : QuarterReference o b f back)
    (onCircle : distanceSq y o = distanceSq b o) (ne : b ≠ y) :
    distanceSq back o = distanceSq b o ∧
    Fold.mirror b y back = quarterImage o b f y ∧
    (Fold.side b y back = 0 ↔ y = opposite o b) := by
  let v := if referenceLeft o b f then Real.sqrt (1/3) else -Real.sqrt (1/3)
  have front : f = applyTurn o b 0 v := by
    simpa [referenceLeft,v] using reference_quarter o b f ref.radius ref.onCircle ref.bisects
  have fixed : back = applyTurn o b 0 (-v) := by simp [ref.antipode,front,opposite,compose]
  have sq : 3*v^2=1 := by
    have hs := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 1/3)
    unfold v
    split <;> (try rw [neg_sq]) <;> linarith only [hs]
  rw [fixed]
  exact ⟨by simp [radius_turn,sq],mirror_quarter _ _ _ ne onCircle v,back_fixed_iff ne onCircle sq⟩

private theorem mirror_hits {o b f back y h : Pair ℝ} (ref : QuarterReference o b f back)
    (onCircle : distanceSq y o = distanceSq b o) (ne : b ≠ y)
    (onDiameter : Fold.side b y h = 0) (radius : distanceSq h o = distanceSq b o)
    (off : Fold.side b y back ≠ 0) :
    back ≠ quarterImage o b f y ∧ ∀ z,
      distanceSq z h = distanceSq h back ∧ distanceSq z o = distanceSq o b ↔
        z = back ∨ z = quarterImage o b f y := by
  let pt (x : Pair ℝ) : (Set.univ : Set (Pair ℝ)) := ⟨x,Set.mem_univ _⟩
  have orient := (quarter_distances ref y).1
  have distinct : pt o ≠ pt b := by
    intro eq
    have same : o = b := congrArg Subtype.val eq
    have pos := ref.radius
    simp [same,distanceSq,diff,form] at pos
  let c : CircleCipher.Circle Set.univ := ⟨pt o,pt b,pt f,distinct,orient⟩
  let boundary (z : Pair ℝ) (hz : distanceSq z o = distanceSq b o) : c.Boundary :=
    ⟨pt z,hz.trans (swap _ _)⟩
  obtain ⟨backOn,mirror,_⟩ := base_and_mirror ref onCircle ne
  have closed : Closed (Set.univ : Set (Pair ℝ)) := fun _ _ _ _ _ _ _ _ => Set.mem_univ _
  obtain ⟨m,hm,bm,allHits⟩ := auxiliary_hits closed c (boundary b rfl) (boundary y onCircle)
    (boundary back backOn) (boundary h radius) (fun eq => ne (congrArg (fun x : c.Boundary => x.val.val) eq))
    onDiameter off
  have pos : m.val.val = quarterImage o b f y := hm.trans mirror
  have onM : distanceSq (quarterImage o b f y) o = distanceSq o b := pos ▸ m.property
  refine ⟨fun eq => bm (Subtype.ext (Subtype.ext (eq.trans pos.symm))), ?_⟩
  intro z
  constructor
  · rintro ⟨hz,hc⟩
    let w := boundary z (hc.trans (swap _ _))
    rcases (allHits w).mp hz with eq | eq
    · exact Or.inl (congrArg (fun x : c.Boundary => x.val.val) eq)
    · exact Or.inr ((congrArg (fun x : c.Boundary => x.val.val) eq).trans pos)
  · rintro (rfl | rfl)
    · exact ⟨swap _ _,backOn.trans (swap _ _)⟩
    · exact ⟨pos ▸ (allHits m).mpr (Or.inr rfl),onM⟩

/-- Finite positions sufficient for this scan, relative to its input frame.
Only the branch which reflects the backward reference needs its mirror. -/
noncomputable def needed (o b f back y p q : Pair ℝ) : List (Pair ℝ) :=
  let side := result o y (distanceSq b o) (distanceSq p q)
  let left := referenceLeft o b f
  [side left,side (!left)] ++ (if y = b then [] else
    [firstTip b y,secondTip b y,diameter o b y true,diameter o b y false] ++
    (if y = opposite o b then [] else [back,quarterImage o b f y]))

private def Finishes (s : Frame M) (stock : List s.Point) (plan : Plan s.Point)
    (target : Pair ℝ) (passes : ℕ) : Prop :=
  let run := plan.run (comparison s.interp s.catalog s.unique) stock
  run.point.map s.pos = some target ∧ run.scans.length = passes

private theorem pair_then (s : Frame M) (stock : List s.Point) (l k : TieLocus s.Point)
    {use : s.Point → s.Point → Plan s.Point} {u v target n}
    (found : distinctPair (scan (comparison s.interp s.catalog s.unique) l k stock).1 = some (u,v))
    (later : Finishes s stock (use u v) target n) :
    Finishes s stock (.pair l k use) target (n+1) := by
  simpa only [Finishes,Plan.run,Plan.runWith,found,List.length_cons,Nat.succ_inj] using later

/-- On a stock containing the requested endpoints, all three branches return
the signed swing, with one, three or four scans of that stock respectively. -/
theorem schedule_correct (s : Frame M) (stock : List s.Point) (o b f back y p q : s.Point)
    (ref : QuarterReference (s.pos o) (s.pos b) (s.pos f) (s.pos back))
    (onCircle : distanceSq (s.pos y) (s.pos o) = distanceSq (s.pos b) (s.pos o))
    (opening : Opening (distanceSq (s.pos b) (s.pos o)) (distanceSq (s.pos p) (s.pos q)))
    (available : ∀ z ∈ needed (s.pos o) (s.pos b) (s.pos f) (s.pos back) (s.pos y) (s.pos p) (s.pos q),
      z ∈ stock.map s.pos) (forward : Bool) :
    let run := (schedule o b f back y p q forward).run (comparison s.interp s.catalog s.unique) stock
    let left := referenceLeft (s.pos o) (s.pos b) (s.pos f)
    run.point.map s.pos = some (result (s.pos o) (s.pos y) (distanceSq (s.pos b) (s.pos o))
        (distanceSq (s.pos p) (s.pos q)) (if forward then left else !left)) ∧
      run.scans.length = (if y = b then 1 else if s.pos y = opposite (s.pos o) (s.pos b) then 3 else 4) := by
  let O := s.pos o
  let B := s.pos b
  let F := s.pos f
  let K := s.pos back
  let Y := s.pos y
  let left := referenceLeft O B F
  let side := result O Y (distanceSq B O) (distanceSq (s.pos p) (s.pos q))
  let target := side (if forward then left else !left)
  let main := TieLocus.circle o (o,b)
  let chord := TieLocus.circle y (p,q)
  change Finishes s stock (schedule o b f back y p q forward) target _
  have input (z) (hz : z ∈ needed O B F K Y (s.pos p) (s.pos q)) := available z hz
  obtain ⟨a,d,first,hits⟩ := read_pair s stock main chord
    (input (side left) (by simp [needed,side,left]))
    (input (side (!left)) (by simp [needed,side,left])) (swing_separated opening onCircle left) (by
      intro z
      change distanceSq z O = distanceSq O B ∧ distanceSq z Y = _ ↔ _
      rw [swap O B]
      exact swing_hits opening onCircle left z)
  have final (m : s.Point) (mark : s.pos m = quarterImage O B F Y) :
      Finishes s stock (.select a d m forward) target 0 := by
    have correct := selection_correct s a d m opening onCircle left forward mark hits
    exact ⟨congrArg some correct,rfl⟩
  unfold schedule
  by_cases base : y = b
  · simp only [ite_eq_left base]
    apply pair_then _ _ _ _ first
    apply final
    change F = quarterImage O B F (s.pos y)
    rw [base]
    simpa [O,B,F,quarterImage,referenceLeft] using reference_quarter _ _ _ ref.radius ref.onCircle ref.bisects
  · have diff : B ≠ Y := s.unique.ne (Ne.symm base)
    simp only [ite_eq_right base]
    have inStock (z) (hz : z ∈ [firstTip B Y, secondTip B Y, diameter O B Y true, diameter O B Y false]) :
        z ∈ stock.map s.pos := input z (by simp only [needed,ite_eq_right (Ne.symm diff),List.mem_append]; exact Or.inr (Or.inl hz))
    let circleB := TieLocus.circle b (b,y)
    let circleY := TieLocus.circle y (b,y)
    obtain ⟨t,u,foundTips,_⟩ := read_pair s stock circleB circleY
      (inStock _ (by simp)) (inStock _ (by simp)) (tips B Y diff).1 (tips B Y diff).2
    let bis := TieLocus.bisector b y
    have diam := diameter_hits O B Y diff onCircle ref.radius
    have diameterSpec (z) : Incident (bis.locus s) z ∧ Incident (main.locus s) z ↔
        z = diameter O B Y true ∨ z = diameter O B Y false := by
      change Incident _ z ∧ distanceSq z O = distanceSq O B ↔ _
      rw [swap O B]
      exact diam.2 z
    obtain ⟨h,k,foundDiam,ends⟩ := read_pair s stock bis main
      (inStock (diameter O B Y true) (by simp)) (inStock (diameter O B Y false) (by simp)) diam.1 diameterSpec
    have onEnds (z) : Incident (bis.locus s) z ∧ Incident (main.locus s) z ↔ z = s.pos h ∨ z = s.pos k := by
      rcases ends with ⟨ha,kb⟩ | ⟨kb,ha⟩
      · rw [ha,kb]; exact diameterSpec z
      · rw [ha,kb,or_comm]; exact diameterSpec z
    obtain ⟨backOn,mirror,fixed⟩ := base_and_mirror ref onCircle diff
    have axis (z) : Incident (bis.locus s) z ↔ Fold.side B Y z = 0 := by
      change Incident (.line (secondTip B Y) (firstTip B Y)) z ↔ _
      rw [bisector_line,Fold.side,sub_eq_zero,eq_comm]
    have backCircle : Incident (main.locus s) K := backOn.trans (swap _ _)
    have branch : back = h ∨ back = k ↔ Y = opposite O B := by
      rw [← fixed, ← axis]
      have coord : back = h ∨ back = k ↔ K = s.pos h ∨ K = s.pos k :=
        or_congr s.unique.eq_iff.symm s.unique.eq_iff.symm
      rw [coord, ← onEnds]; exact and_iff_left backCircle
    by_cases anti : Y = opposite O B
    · rw [ite_eq_left anti]
      apply pair_then _ _ _ _ first
      apply pair_then _ _ _ _ foundTips
      apply pair_then _ _ _ _ foundDiam
      rw [ite_eq_left (branch.mpr anti)]
      exact final back (((Fold.mirror_fixed diff _).mpr (fixed.mpr anti)).symm.trans mirror)
    · rw [ite_eq_right anti]
      apply pair_then _ _ _ _ first
      apply pair_then _ _ _ _ foundTips
      apply pair_then _ _ _ _ foundDiam
      rw [ite_eq_right (fun eq => anti (branch.mp eq))]
      obtain ⟨line,rad⟩ := (onEnds (s.pos h)).mpr (Or.inl rfl)
      have off : Fold.side B Y K ≠ 0 := fun hz => anti (fixed.mp hz)
      let aux := TieLocus.circle h (h,back)
      have both := mirror_hits ref onCircle diff ((axis _).mp line) (rad.trans (swap _ _)) off
      have extra (z) (hz : z ∈ [K,quarterImage O B F Y]) := input z (by
        simp only [needed,ite_eq_right (Ne.symm diff),ite_eq_right anti,List.mem_append]
        exact Or.inr (Or.inr hz))
      obtain ⟨u,v,last,pair⟩ := read_pair s stock aux main
        (extra K (by simp)) (extra (quarterImage O B F Y) (by simp)) both.1 both.2
      apply pair_then _ _ _ _ last
      apply final
      rcases pair with ⟨hu,hv⟩ | ⟨hv,hu⟩
      · rw [ite_eq_left (s.unique hu)]; exact hv
      · rw [ite_eq_right (fun eq => both.1 ((congrArg s.pos eq.symm).trans hu))]; exact hu

def Stock.ofFrame (s : Frame M) (old : P → s.Point) (a b : s.Point) : Stock M P :=
  ⟨_,s.ops,s.catalog,old,a,b⟩

private def EitherOrder (a b x y : Pair ℝ) := (a = x ∧ b = y) ∨ (b = x ∧ a = y)

private theorem draw_pair (s : Frame M) (old : P → s.Point) (l k : Locus s.Point) (x y : Pair ℝ)
    (ok : Admissible (l.map s.pos) (k.map s.pos)) (ne : x ≠ y)
    (hits : ∀ z, Incident (l.map s.pos) z ∧ Incident (k.map s.pos) z ↔ z = x ∨ z = y) :
    ∃ (t : Frame M) (keep : s.Point → t.Point) (a b : t.Point),
      draw s.ops s.catalog old l k = some (Stock.ofFrame t (keep ∘ old) a b) ∧ Frame.Run s t ∧
      (∀ p, t.pos (keep p) = s.pos p) ∧ EitherOrder (t.pos a) (t.pos b) x y ∧ x ∈ t.domain ∧ y ∈ t.domain := by
  obtain ⟨i,hl,hk⟩ := (s.can_step l k).mpr ok
  have common z : z ∈ i.out.placed.points.map i.next.pos ↔ z = x ∨ z = y := by
    rw [i.mem_results_iff,hl,hk]; exact hits z
  obtain ⟨a,b,found,order⟩ := pair_of_hits _ _ i.next.unique _ _ ne common
  have run := i.performed
  rw [hl,hk] at run
  refine ⟨i.next,i.out.placed.old,a,b,?_,Frame.Run.start.step i,i.old_pos,order,?_,?_⟩
  · unfold draw
    rw [run]
    dsimp only
    have pair : distinctPair (P := i.out.placed.stage.Point) i.out.placed.points = some (a,b) := found
    rw [pair]
    rfl
  · obtain ⟨p,_,hp⟩ := List.mem_map.mp ((common x).mpr (Or.inl rfl))
    exact ⟨p,hp⟩
  · obtain ⟨p,_,hp⟩ := List.mem_map.mp ((common y).mpr (Or.inr rfl))
    exact ⟨p,hp⟩

private theorem positive_ne {p q : Pair ℝ} (pos : 0 < distanceSq p q) : p ≠ q := by
  rintro rfl; simp [distanceSq,diff,form] at pos

private theorem flip_line (a b z : Pair ℝ) : Incident (.line a b) z ↔ Incident (.line b a) z := by
  change det (diff z a) (diff b a) = 0 ↔ det (diff z b) (diff a b) = 0
  have opposite : det (diff z a) (diff b a) = -det (diff z b) (diff a b) := by
    dsimp [diff,det]; ring
  rw [opposite,neg_eq_zero]

/-- The four geometric instructions that can produce pairs are executed on
the local catalog. Old creations retain their identities and positions. -/
theorem prepareStock_correct (s : Frame M) (o b f back y p q : s.Point)
    (ref : QuarterReference (s.pos o) (s.pos b) (s.pos f) (s.pos back))
    (circle : distanceSq (s.pos y) (s.pos o) = distanceSq (s.pos b) (s.pos o))
    (opening : Opening (distanceSq (s.pos b) (s.pos o)) (distanceSq (s.pos p) (s.pos q))) :
    ∃ (t : Frame M) (old : s.Point → t.Point) (a d : t.Point),
      prepareStock s.ops s.catalog o b back y p q = some (Stock.ofFrame t old a d) ∧ Frame.Run s t ∧
      (∀ v, t.pos (old v) = s.pos v) ∧
      ∀ z ∈ needed (s.pos o) (s.pos b) (s.pos f) (s.pos back) (s.pos y) (s.pos p) (s.pos q), z ∈ t.domain := by
  let O := s.pos o
  let B := s.pos b
  let Y := s.pos y
  let F := s.pos f
  let K := s.pos back
  let D := distanceSq B O
  let side := result O Y D (distanceSq (s.pos p) (s.pos q))
  let left := referenceLeft O B F
  have ob := (positive_ne ref.radius).symm
  obtain ⟨t,g,w,v,first,st,keep,_,cw,cv⟩ := draw_pair s id (.circle o o b) (.circle y p q)
    (side left) (side (!left))
    ⟨ob,positive_ne opening.positive,Or.inl (positive_ne (circle.trans_gt ref.radius))⟩
    (swing_separated opening circle left) (by
      intro z; change distanceSq z O = distanceSq O B ∧ _ ↔ _
      rw [swap O B]; exact swing_hits opening circle left z)
  have endpoints : ∀ z ∈ [side left,side (!left)], z ∈ t.domain := by simpa using And.intro cw cv
  unfold prepareStock
  rw [first]
  by_cases base : y = b
  · refine ⟨t,g,w,v,by simp [base],st,keep,?_⟩
    change ∀ z ∈ needed O B F K Y _ _, z ∈ t.domain
    have same : Y = B := congrArg s.pos base
    simpa only [needed,ite_eq_left same,List.append_nil] using endpoints
  · have ne : B ≠ Y := s.unique.ne (Ne.symm base)
    let l := Locus.circle (g b) (g b) (g y)
    let k := Locus.circle (g y) (g b) (g y)
    have tl : l.map t.pos = .circle B B Y := by simp [l,Locus.map,keep,B,Y]
    have tk : k.map t.pos = .circle Y B Y := by simp [k,Locus.map,keep,B,Y]
    obtain ⟨u,j,a,d,second,tu,keep₂,tipOrder,ta,tb⟩ := draw_pair t (g ∘ id) l k
      (firstTip B Y) (secondTip B Y)
      (by rw [tl,tk]; exact ⟨ne,ne,Or.inl ne.symm⟩) (tips B Y ne).1
      (by rw [tl,tk]; exact (tips B Y ne).2)
    let old := j ∘ g
    have retained v : u.pos (old v) = s.pos v := (keep₂ _).trans (keep v)
    let axis := Locus.line a d
    let main := Locus.circle (old o) (old o) (old b)
    have mainPos : main.map u.pos = .circle O O B := by simp [main,Locus.map,retained,O,B]
    have axisOK : Nondegenerate (axis.map u.pos) := by
      change u.pos a ≠ u.pos d
      rcases tipOrder with ⟨ha,hd⟩ | ⟨hd,ha⟩
      · rw [ha,hd]; exact (tips B Y ne).1
      · rw [ha,hd]; exact (tips B Y ne).1.symm
    have line z : Incident (axis.map u.pos) z ↔ Incident (.line (secondTip B Y) (firstTip B Y)) z := by
      change Incident (.line (u.pos a) (u.pos d)) z ↔ _
      rcases tipOrder with ⟨ha,hd⟩ | ⟨hd,ha⟩
      · rw [ha,hd]; exact flip_line _ _ _
      · rw [ha,hd]
    let h₁ := diameter O B Y true
    let h₂ := diameter O B Y false
    have diam := diameter_hits O B Y ne circle ref.radius
    have dh z : Incident (axis.map u.pos) z ∧ Incident (main.map u.pos) z ↔ z = h₁ ∨ z = h₂ := by
      rw [line,mainPos]
      change _ ∧ distanceSq z O = distanceSq O B ↔ _
      rw [swap O B]; exact diam.2 z
    obtain ⟨v,kp,h,k',third,uv,keep₃,diamOrder,ha,hb⟩ := draw_pair u old axis main h₁ h₂
      (by rw [mainPos]; exact ⟨axisOK,ob,trivial⟩) diam.1 dh
    let through := kp ∘ old
    have kept w : v.pos (through w) = s.pos w := (keep₃ _).trans (retained w)
    have elapsed := (st.append tu).append uv
    have stock : ∀ z ∈ [side left,side (!left)] ++ [firstTip B Y,secondTip B Y,h₁,h₂], z ∈ v.domain := by
      intro z hz
      rcases List.mem_append.mp hz with hz | hz
      · exact uv.retains (tu.retains (endpoints z hz))
      · exact (show ∀ z ∈ [firstTip B Y,secondTip B Y,h₁,h₂], z ∈ v.domain by
          simpa using And.intro (uv.retains ta) ⟨uv.retains tb,ha,hb⟩) z hz
    have axisSide z : Incident (axis.map u.pos) z ↔ Fold.side B Y z = 0 := by
      rw [line,bisector_line,Fold.side,sub_eq_zero,eq_comm]
    obtain ⟨backOn,_,fixed⟩ := base_and_mirror ref circle ne
    have onAxis z : Fold.side B Y z = 0 ∧ distanceSq z O = D ↔ z = v.pos h ∨ z = v.pos k' := by
      have hits := dh z
      rw [axisSide,mainPos] at hits
      change (_ ∧ distanceSq z O = distanceSq O B ↔ _) at hits
      rw [swap O B] at hits
      rcases diamOrder with ⟨hh,hk⟩ | ⟨hk,hh⟩
      · rw [hh,hk]; exact hits
      · rw [hh,hk,or_comm]; exact hits
    have isBack : through back = h ∨ through back = k' ↔ Y = opposite O B := by
      calc
        _ ↔ v.pos (through back) = v.pos h ∨ v.pos (through back) = v.pos k' :=
          or_congr v.unique.eq_iff.symm v.unique.eq_iff.symm
        _ ↔ Fold.side B Y K = 0 ∧ distanceSq K O = D := by rw [kept]; exact (onAxis K).symm
        _ ↔ _ := (and_iff_left backOn).trans fixed
    simp only [bind,Option.bind,base,ite_false]
    change (∃ t' old' a' d', (do
      let tips ← draw t.ops t.catalog (g ∘ id) l k
      let axis ← draw tips.ops tips.catalog tips.old (.line tips.first tips.second)
        (.circle (tips.old o) (tips.old o) (tips.old b))
      if axis.old back = axis.first ∨ axis.old back = axis.second then return axis
      draw axis.ops axis.catalog axis.old (.circle axis.first axis.first (axis.old back))
        (.circle (axis.old o) (axis.old o) (axis.old b))) = some (Stock.ofFrame t' old' a' d') ∧ _)
    rw [second]
    dsimp only [bind,Option.bind,Stock.ofFrame]
    simp only [Function.comp_id] at *
    change draw u.ops u.catalog old (.line a d) (.circle (old o) (old o) (old b)) = _ at third
    dsimp only [old,Function.comp_apply] at third
    simp only [Function.comp_apply]
    rw [third]
    dsimp only [bind,Option.bind,Stock.ofFrame]
    by_cases anti : Y = opposite O B
    · refine ⟨v,through,h,k',?_,elapsed,kept,?_⟩
      · rw [ite_eq_left (isBack.mpr anti)]; rfl
      · change ∀ z ∈ needed O B F K Y _ _, z ∈ v.domain
        simpa only [needed,ite_eq_right ne.symm,ite_eq_left anti,List.append_nil] using stock
    · have off : Fold.side B Y K ≠ 0 := fun hz => anti (fixed.mp hz)
      have reached := (onAxis (v.pos h)).mpr (Or.inl rfl)
      let aux := Locus.circle h h (through back)
      let c := Locus.circle (through o) (through o) (through b)
      have auxPos : aux.map v.pos = .circle (v.pos h) (v.pos h) K := by simp [aux,Locus.map,kept,K]
      have mainAt : c.map v.pos = .circle O O B := by simp [c,Locus.map,kept,O,B]
      have two := mirror_hits ref circle ne reached.1 reached.2 off
      have nk : v.pos h ≠ K := by intro eq; exact off (eq ▸ reached.1)
      obtain ⟨last,lift,z,z',fourth,vl,keep₄,_,_,quarter⟩ := draw_pair v through aux c K
        (quarterImage O B F Y)
        (by rw [auxPos,mainAt]; exact ⟨nk,ob,Or.inl (positive_ne (reached.2.trans_gt ref.radius)).symm⟩)
        two.1 (by rw [auxPos,mainAt]; exact two.2)
      refine ⟨last,lift ∘ through,z,z',?_,elapsed.append vl,fun v => (keep₄ _).trans (kept v),?_⟩
      · have different := fun eq => anti (isBack.mp eq)
        rw [ite_eq_right different]; exact fourth
      · intro z hz
        change z ∈ [side left,side (!left)] ++ (if Y = B then [] else
          [firstTip B Y,secondTip B Y,h₁,h₂] ++ (if Y = opposite O B then [] else [K,quarterImage O B F Y])) at hz
        rw [ite_eq_right ne.symm,ite_eq_right anti,← List.append_assoc] at hz
        rcases List.mem_append.mp hz with prev | rest
        · exact vl.retains (stock z prev)
        · have here : K ∈ last.domain := (elapsed.append vl).retains ⟨back,rfl⟩
          exact (show ∀ z ∈ [K,quarterImage O B F Y], z ∈ last.domain by simpa using And.intro here quarter) z rest

/-- Identify the returned position and account for each actual question in
the execution. The inspection count and coordinates are proof quantities. -/
def Reading.Verifies (r : Reading M) (O B F Y P Q : Pair ℝ)
    (pos : Ruler.Point r.steps → Pair ℝ) (C : ObserverAxioms.Comparison (Ruler.Point r.steps)) : Prop :=
    Function.Injective pos ∧ (∀ u v, C.lt u v ↔ IntersectionPlacement.geometricLess pos u v) ∧
    ∀ forward, let run := r.run C forward
      let stock := heldPoints r.steps
      let left := referenceLeft O B F
      run.point.map pos = some (result O Y (distanceSq B O) (distanceSq P Q) (if forward then left else !left)) ∧
      run.scans.length = (if Y = B then 1 else if Y = opposite O B then 3 else 4) ∧
      run.questions.length =
        (run.scans.map fun l => stock.length + (stock.filter (fun x => DifferenceTest.answer C (l.question x))).length).sum + 1 ∧
      (run.questions.length ≤ 2 * stock.length + 1 ↔ Y = B)

def Reading.Correct (r : Reading M) (O B F Y P Q : Pair ℝ) : Prop :=
  ∃ pos C, r.Verifies O B F Y P Q pos C

theorem verifies_stock (s t : Frame M) (g : s.Point → t.Point) (o b f back y p q : s.Point)
    (ref : QuarterReference (s.pos o) (s.pos b) (s.pos f) (s.pos back))
    (circle : distanceSq (s.pos y) (s.pos o) = distanceSq (s.pos b) (s.pos o))
    (opening : Opening (distanceSq (s.pos b) (s.pos o)) (distanceSq (s.pos p) (s.pos q)))
    (retains : ∀ v, t.pos (g v) = s.pos v)
    (all : ∀ z ∈ needed (s.pos o) (s.pos b) (s.pos f) (s.pos back) (s.pos y) (s.pos p) (s.pos q), z ∈ t.domain) :
    let plan sign := schedule (g o) (g b) (g f) (g back) (g y) (g p) (g q) sign
    (Reading.mk t.catalog.steps plan).Verifies (s.pos o) (s.pos b) (s.pos f) (s.pos y) (s.pos p) (s.pos q)
      t.pos (comparison t.interp t.catalog t.unique) := by
  intro plan
  let C := comparison t.interp t.catalog t.unique
  let stock := heldPoints t.catalog.steps
  refine ⟨t.unique,fun u v => less_iff t.interp t.catalog u v,?_⟩
  intro forward
  have runs := schedule_correct t stock (g o) (g b) (g f) (g back) (g y) (g p) (g q)
    (by simpa only [retains] using ref) (by simpa only [retains] using circle)
    (by simpa only [retains] using opening) (by
      simp only [retains]
      intro z hz
      obtain ⟨v,eq⟩ := all z hz
      exact List.mem_map.mpr ⟨v,heldPoints_complete _ _,eq⟩) forward
  dsimp only at runs
  simp only [retains] at runs
  have same : g y = g b ↔ s.pos y = s.pos b := by
    rw [← retains y,← retains b]
    exact t.unique.eq_iff.symm
  simp only [same] at runs
  obtain ⟨point,count⟩ := runs
  have success : ((plan forward).run C stock).point.isSome = true := by
    simpa only [Option.isSome_map,Option.isSome_some] using congrArg Option.isSome point
  refine ⟨point,count,?_,?_⟩
  · have cost := scan_accounting C stock (plan forward)
    dsimp only at cost
    rw [success] at cost
    simpa only [Reading.run,stock,ite_true] using cost
  · have nonempty : 0 < stock.length :=
      List.length_pos_of_mem (heldPoints_complete t.catalog.steps (g o))
    exact base_iff_count C stock (plan forward) nonempty _ _ success count

theorem prepare_correct (s : Frame M) (o b f back y p q : s.Point)
    (ref : QuarterReference (s.pos o) (s.pos b) (s.pos f) (s.pos back))
    (circle : distanceSq (s.pos y) (s.pos o) = distanceSq (s.pos b) (s.pos o))
    (opening : Opening (distanceSq (s.pos b) (s.pos o)) (distanceSq (s.pos p) (s.pos q))) :
    ∃ r, prepare s.ops s.catalog o b f back y p q = some r ∧
      r.Correct (s.pos o) (s.pos b) (s.pos f) (s.pos y) (s.pos p) (s.pos q) := by
  obtain ⟨t,g,a,d,made,_,retains,all⟩ := prepareStock_correct s o b f back y p q ref circle opening
  let plan sign := schedule (g o) (g b) (g f) (g back) (g y) (g p) (g q) sign
  exact ⟨⟨t.catalog.steps,plan⟩,by simp [prepare,made,Stock.ofFrame,plan],t.pos,_,
    verifies_stock s t g o b f back y p q ref circle opening retains all⟩

open IntersectionPlacement

/-- From the words presented to the recipient through all required creations
and the final reading, for either orientation and either sign. -/
theorem receive_correct [DecidableEq P] {a b : P} {words} {o base f back y p q : Pair ℝ}
    (messages : List.Forall₂ (Presents a b) words [o,base,f,back,y,p,q])
    (ref : QuarterReference o base f back) (circle : distanceSq y o = distanceSq base o)
    (opening : Opening (distanceSq base o) (distanceSq p q)) :
    ∃ r, receive a b words = some r ∧ r.Correct o base f y p q := by
  obtain ⟨d,loaded,I,unique,positions⟩ := Drawing.load_realizes messages Drawing.seed_realizes
  let s : Frame Unit := ⟨_,d.ops,I,d.catalog,unique⟩
  change d.inputs.map s.pos = [q,p,y,back,f,base,o] at positions
  obtain ⟨ql,_,input,hq,rest⟩ := List.map_eq_cons_iff.mp positions
  obtain ⟨pl,_,rfl,hp,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨yl,_,rfl,hy,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨bl,_,rfl,hback,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨fl,_,rfl,hf,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨baseLabel,_,rfl,hb,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨ol,_,rfl,ho,_⟩ := List.map_eq_cons_iff.mp rest
  subst o base f back y p q
  obtain ⟨r,ready,correct⟩ := prepare_correct s ol baseLabel fl bl yl pl ql ref circle opening
  exact ⟨r,by simpa only [receive,loaded,input] using ready,correct⟩

end RelationalCrypto.ChordSwing.Scheduled
