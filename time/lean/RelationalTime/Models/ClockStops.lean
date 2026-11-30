import RelationalTime.Models.PersistentWitness

/-! The two turns in §3.1 for every permitted choice of the stop mark. -/

namespace RelationalTime.Clock
open RelationalSpace Intersections

private theorem mark_splits_base {S : Set (Pair ℝ)} (closed : Closed S) {a b c k : S}
    (sides : (domainComparison S).Congruent (a,b) (a,c)) (between : (domainComparison S).Between a k c) :
    dist (euclidean a) (euclidean k) + dist (euclidean c) (euclidean k) = dist (euclidean a) (euclidean b) := by
  rw [dist_comm (euclidean c) (euclidean k), (domain_congruent ..).mp sides]
  exact dist_add_dist_eq_iff.mpr ((domain_between_iff closed ..).mp between)

private theorem split_side {S : Set (Pair ℝ)} (closed : Closed S) (a b u v k : S)
    (base : a ≠ b)
    (sum : dist (euclidean u) (euclidean k) + dist (euclidean v) (euclidean k) =
      dist (euclidean a) (euclidean b)) :
    ∃ x : S, (domainComparison S).Between a x b ∧
      (∀ y, StopTies (domainComparison S) a b u v k y ↔ y = x) ∧
      euclidean x = AffineMap.lineMap (euclidean a) (euclidean b)
        (dist (euclidean u) (euclidean k) / dist (euclidean a) (euclidean b)) := by
  let length := dist (euclidean a) (euclidean b)
  let radius := dist (euclidean u) (euclidean k)
  let t := radius / length
  have positive : 0 < length := dist_pos.mpr (fun h => base (Subtype.ext (euclidean_injective h)))
  have left : t * length = radius := div_mul_cancel₀ _ positive.ne'
  have right : (1 - t) * length = dist (euclidean v) (euclidean k) := by
    change radius + _ = length at sum
    rw [sub_mul, one_mul, left]
    linarith
  have lo : 0 ≤ t := div_nonneg dist_nonneg positive.le
  have hi : t ≤ 1 := (div_le_one positive).mpr (by
    change radius + _ = length at sum
    linarith [dist_nonneg (x := euclidean v) (y := euclidean k)])
  let x : S := ⟨directedPoint a b t, transport_mem closed a b u k base⟩
  have point : euclidean x = AffineMap.lineMap (euclidean a) (euclidean b) t :=
    euclidean_directed a b t
  refine ⟨x, (domain_between_iff closed ..).mpr ⟨t, ⟨lo, hi⟩, point.symm⟩, ?_, point⟩
  intro y
  simp only [StopTies, domain_congruent]
  constructor
  · rintro ⟨ay, byDist⟩
    apply Subtype.ext
    apply euclidean_injective
    rw [point]
    exact eq_lineMap_of_dist_eq_mul_of_dist_eq_mul (ay.trans left.symm)
      ((dist_comm _ _).trans (byDist.trans right.symm))
  · rintro rfl
    rw [point, dist_left_lineMap, dist_right_lineMap, Real.norm_eq_abs, Real.norm_eq_abs,
      abs_of_nonneg lo, abs_of_nonneg (sub_nonneg.mpr hi)]
    exact ⟨left, right⟩

/-- On equal frame sides, any mark strictly between A and C and closer to A
determines two unique, distinct turns on AB. The strict order and the two
specifications use only comparisons. -/
theorem stops_for_any_mark {S : Set (Pair ℝ)} (closed : Closed S) (a b c k : S)
    (sides : (domainComparison S).Congruent (a,b) (a,c))
    (between : (domainComparison S).Between a k c) (interior : a ≠ k)
    (closer : (domainComparison S).lt (a,k) (c,k)) :
    ∃ near far : S, (domainComparison S).Between a near b ∧ (domainComparison S).Between a far b ∧
      a ≠ near ∧ far ≠ b ∧ (domainComparison S).lt (a,near) (a,far) ∧
      (∀ x, StopTies (domainComparison S) a b a c k x ↔ x = near) ∧
      (∀ x, StopTies (domainComparison S) a b c a k x ↔ x = far) := by
  have sum := mark_splits_base closed sides between
  change dist (euclidean a) (euclidean k) < dist (euclidean c) (euclidean k) at closer
  have ak := dist_pos.mpr (fun h => interior (Subtype.ext (euclidean_injective h)))
  have base : a ≠ b := by rintro rfl; rw [dist_self] at sum; linarith
  obtain ⟨near, onNear, nearSpec, _⟩ := split_side closed a b a c k base sum
  obtain ⟨far, onFar, farSpec, _⟩ := split_side closed a b c a k base ((add_comm ..).trans sum)
  have hn := (domain_congruent ..).mp ((nearSpec near).mpr rfl).1
  have hf := (domain_congruent ..).mp ((farSpec far).mpr rfl).1
  have fb := (domain_congruent ..).mp ((farSpec far).mpr rfl).2
  refine ⟨near, far, onNear, onFar, ?_, ?_, ?_, nearSpec, farSpec⟩
  · rintro rfl; rw [dist_self] at hn; linarith
  · rintro rfl; rw [dist_self] at fb; linarith
  · change dist _ _ < dist _ _
    rwa [hn, hf]

/-- While the hand is on AB, testing the single tie to AK is enough for the
near-stop trigger. This includes intermediate hand positions and every
allowed placement of K. -/
theorem near_stop_test_on_base {S : Set (Pair ℝ)} (closed : Closed S) {a b c k x : S}
    (sides : (domainComparison S).Congruent (a,b) (a,c))
    (between : (domainComparison S).Between a k c) (onBase : (domainComparison S).Between a x b) :
    (domainComparison S).Congruent (a,x) (a,k) ↔ StopTies (domainComparison S) a b a c k x := by
  refine ⟨fun tie => ⟨tie, (domain_congruent ..).mpr ?_⟩, And.left⟩
  have split := mark_splits_base closed sides between
  have hand : dist (euclidean a) (euclidean x) + dist (euclidean x) (euclidean b) =
      dist (euclidean a) (euclidean b) := dist_add_dist_eq_iff.mpr ((domain_between_iff closed ..).mp onBase)
  rw [dist_comm (euclidean b) (euclidean x)]
  linarith [(domain_congruent ..).mp tie]

/-- Proof-side interpretation of the length of a leg for this choice of K.
The observer specifies both endpoints by StopTies. -/
theorem travel_between_stops {S : Set (Pair ℝ)} (closed : Closed S) {a b c k near far : S}
    (sides : (domainComparison S).Congruent (a,b) (a,c))
    (between : (domainComparison S).Between a k c)
    (closer : (domainComparison S).lt (a,k) (c,k))
    (nearTies : StopTies (domainComparison S) a b a c k near)
    (farTies : StopTies (domainComparison S) a b c a k far) :
    dist (euclidean near) (euclidean far) =
      dist (euclidean c) (euclidean k) - dist (euclidean a) (euclidean k) := by
  have sum := mark_splits_base closed sides between
  change dist (euclidean a) (euclidean k) < dist (euclidean c) (euclidean k) at closer
  have positive : 0 < dist (euclidean a) (euclidean b) := by
    linarith [dist_nonneg (x := euclidean a) (y := euclidean k)]
  have base : a ≠ b := by rintro rfl; simp at positive
  obtain ⟨x, _, nx, xline⟩ := split_side closed a b a c k base sum
  obtain ⟨y, _, fy, yline⟩ := split_side closed a b c a k base ((add_comm ..).trans sum)
  rw [(nx _).mp nearTies, (fy _).mp farTies, xline, yline, dist_lineMap_lineMap,
    Real.dist_eq, ← sub_div, abs_of_nonpos (div_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr closer.le) positive.le),
    neg_mul, div_mul_cancel₀ _ positive.ne', neg_sub]

/-- Use the actual seed-generated frame of the time paper. For any admissible
K, either phase has its unique prescribed position. On every outward or
returning leg, entry into the near tie is precisely the returning transition. -/
theorem seed_clock_for_any_mark (k : generated Frame.seed.domain) :
    let D := domainComparison (generated Frame.seed.domain)
    let a := Persistent.inPlane Persistent.initial .left
    let b := Persistent.inPlane Persistent.initial .right
    let c := Persistent.inPlane Persistent.initial .corner
    D.Between a k c → a ≠ k → D.lt (a,k) (c,k) →
    ∃ turn : Phase → ↥(generated Frame.seed.domain),
      (∀ phase, D.Between a (turn phase) b) ∧
      (∀ phase x, (match phase with
        | .nearLeft => StopTies D a b a c k x
        | .nearRight => StopTies D a b c a k x) ↔ x = turn phase) ∧
      ∀ {i j}, Motion i j →
        ((¬ D.Congruent (a,turn i) (a,k) ∧ D.Congruent (a,turn j) (a,k)) ↔ j = .nearLeft) := by
  intro D a b c between interior closer
  have sides : D.Congruent (a,b) (a,c) := by
    rw [domain_congruent, ← sq_eq_sq₀ dist_nonneg dist_nonneg, euclidean_dist_sq, euclidean_dist_sq]
    norm_num [a, b, c, Persistent.inPlane, Persistent.positions, distanceSq, form, diff]
  obtain ⟨near, far, onNear, onFar, _, _, ordered, nearSpec, farSpec⟩ :=
    stops_for_any_mark (generated_closed _) a b c k sides between interior closer
  have distinct : far ≠ near := by
    rintro rfl
    exact D.order.irrefl _ ordered
  have nearTest := ((near_stop_test_on_base (generated_closed _) sides between onNear).trans (nearSpec near)).mpr rfl
  have farTest := mt ((near_stop_test_on_base (generated_closed _) sides between onFar).trans (nearSpec far)).mp distinct
  let turn : Phase → ↥(generated Frame.seed.domain)
    | .nearLeft => near
    | .nearRight => far
  refine ⟨turn, ?_, ?_, ?_⟩
  · rintro (_ | _)
    · exact onNear
    · exact onFar
  · rintro (_ | _) x
    · exact nearSpec x
    · exact farSpec x
  · intro i j move
    cases move <;> simp [turn, D, nearTest, farTest]

end RelationalTime.Clock
