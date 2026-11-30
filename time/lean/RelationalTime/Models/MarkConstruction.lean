import RelationalTime.Models.ReturnMarkers

/-! The finite line–circle instruction for §3.4, using the actual clock identities
and the space paper's construction on a finite catalog. -/

namespace RelationalTime.Clock.ReturnMarkers
open RelationalSpace RatioPlane Intersections

/-- The proof reindexes the eight setup creations for the space catalog. -/
private def rulerOrder : (steps : List Unit) → Ruler.Point steps ≃ Fin (steps.length + 1)
  | [] => finOneEquiv.symm
  | _ :: steps => (rulerOrder steps).optionCongr.trans (finSuccEquiv _).symm

def catalogLabels : (ms : List Unit) → Ruler.Point (ms ++ List.replicate 7 ()) ≃ Point ms
  | [] => (rulerOrder _).trans Persistent.setupOrder
  | _ :: ms => (catalogLabels ms).optionCongr

private def catalog (s : Persistent.State) (ms : List Unit) : Stage Unit :=
  ⟨ms ++ List.replicate 7 (), address s ms ∘ catalogLabels ms, ()⟩

/-- The same finite clock, in the representation accepted by the space construction. -/
def markingFrame (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit) : Frame Unit :=
  Frame.marked (catalog s ms) ((distinct_positions s valid ms).comp (catalogLabels ms).injective)

private theorem label_pos (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (p : Point ms) :
    (markingFrame s valid ms).pos ((catalogLabels ms).symm p) = (clockPoint s ms p).val := by
  change ((clockPoint s ms ((catalogLabels ms) ((catalogLabels ms).symm p))).val) = _
  rw [Equiv.apply_symm_apply]

private theorem intersection_positions (n : ℝ) (x : Pair ℝ) :
    (Incident (.line (0,1) (0,0)) x ∧ Incident (.circle (0,-n) (0,1) (0,0)) x) ↔
      x = (0,1-n) ∨ x = (0,-(n+1)) := by
  rcases x with ⟨u,v⟩
  simp [Incident, det, diff, distanceSq, form, Prod.ext_iff]
  constructor
  · rintro ⟨rfl, h⟩
    simp at h
    rcases h with h | h
    all_goals grind
  · rintro (⟨rfl,rfl⟩ | ⟨rfl,rfl⟩) <;> simp

/-- On entering the tie, the instruction obtained by reading the apparatus runs
in the finite space catalog. Its only new creation is precisely the next mark. -/
theorem markOnEntry_constructs (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (before : ObserverAxioms.Comparison Persistent.Point) (away : atStop before = false)
    (entered : atStop (Persistent.comparison s valid) = true)
    (presented : List (Point ms)) (allHeld : ∀ p, p ∈ presented) :
    let frame := markingFrame s valid ms
    let label := (catalogLabels ms).symm
    let corner := held ms .corner
    let origin := endpoint ms (Ruler.origin ms)
    let fresh := (clockPoint s (() :: ms) (endpoint (() :: ms) (Ruler.tip (() :: ms)))).val
    ∃ l k : Locus (Point ms),
      markOnEntry before (Persistent.comparison s valid) (comparison s valid ms) corner origin
        (offTrack ms) presented = some (l, k) ∧
      ∃ i : frame.Step, i.left = l.map label ∧ i.right = k.map label ∧
        fresh ∉ frame.domain ∧ i.next.domain = insert fresh frame.domain := by
  intro frame label corner origin fresh
  let tip := endpoint ms (Ruler.tip ms)
  refine ⟨.line corner origin, .circle tip corner origin, ?_, ?_⟩
  · simp only [markOnEntry, onHandChange, away, entered, Bool.not_false, Bool.and_self,
      ↓reduceIte, read_from_apparatus s valid ms presented allHeld, origin, tip]
  have hc : frame.pos (label corner) = (0,1) := by
    rw [label_pos]; simp [corner, clockPoint, held_position, Persistent.positions]
  have ha : frame.pos (label origin) = (0,0) := by
    rw [label_pos]; simp [origin, clockPoint, endpoint_position]
  have ht : frame.pos (label tip) = (0,-(ms.length : ℝ)) :=
    (label_pos s valid ms tip).trans (tip_location s ms)
  have hf : fresh = (0,-((ms.length : ℝ)+1)) := by simp [fresh, tip_location]
  have oldHit : ((0,1-(ms.length : ℝ)) : Pair ℝ) ∈ frame.domain := by
    cases ms with
    | nil => exact ⟨label corner, by simpa using hc⟩
    | cons u rest =>
      refine ⟨label (some (endpoint rest (Ruler.tip rest))), ?_⟩
      rw [label_pos]
      change (clockPoint s rest (endpoint rest (Ruler.tip rest))).val = _
      rw [tip_location]
      simp
  have freshNew : fresh ∉ frame.domain := by
    rintro ⟨p, eq⟩
    let q := (catalogLabels ms) p
    have same : (clockPoint s ms q).val = fresh := by
      rw [← label_pos s valid ms q]
      rw [(catalogLabels ms).symm_apply_apply p]
      exact eq
    have sameQ : position s (() :: ms) (some q) =
        position s (() :: ms) (endpoint (() :: ms) (Ruler.tip (() :: ms))) := by
      apply Prod.ext
      · exact Rat.cast_injective (α := ℝ) (congrArg Prod.fst same)
      · exact Rat.cast_injective (α := ℝ) (congrArg Prod.snd same)
    cases (distinct_positions s valid (() :: ms) sameQ)
  obtain ⟨i, hl, hk⟩ := (frame.can_step (.line (label corner) (label origin))
    (.circle (label tip) (label corner) (label origin))).mpr (by
      simp [Locus.map, Admissible, Nondegenerate, hc, ha])
  refine ⟨i, hl, hk, freshNew, ?_⟩
  rw [i.domain_eq, hl, hk]
  ext x
  simp only [Locus.map, hc, ha, ht, Set.mem_union, Set.mem_ofPred_eq, intersection_positions,
    Set.mem_insert_iff, hf]
  constructor
  · rintro (heldPoint | inward | outward)
    · exact Or.inr heldPoint
    · exact Or.inr (inward ▸ oldHit)
    · exact Or.inl outward
  · rintro (outward | heldPoint)
    · exact Or.inr (Or.inr outward)
    · exact Or.inl heldPoint

/-- An enlarged setup can already contain this very endpoint. Catalog identity
then forces the line–circle construction to reuse its occupant. -/
theorem occupied_return_mark (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit) :
    let fresh := (clockPoint s (() :: ms) (endpoint (() :: ms) (Ruler.tip (() :: ms)))).val
    ∃ (frame : Frame Unit) (p : frame.Point), Frame.Run (markingFrame s valid ms) frame ∧ frame.pos p = fresh ∧
      ∀ (extended : Frame Unit) (keep : frame.Point → extended.Point),
        (∀ q, extended.pos (keep q) = frame.pos q) → ∀ q, extended.pos q = fresh → q = keep p := by
  intro fresh
  let frame := markingFrame s valid ms
  have vertex (p : Persistent.Point) : (clockPoint s ms (held ms p)).val ∈ frame.domain :=
    ⟨(catalogLabels ms).symm _, label_pos s valid ms _⟩
  have seedHeld : Frame.seed.domain ⊆ frame.domain := by
    rw [Frame.seed_domain]
    intro p hp
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at hp
    rcases hp with rfl | rfl | rfl
    · simpa [clockPoint, held_position, Persistent.positions] using vertex .left
    · simpa [clockPoint, held_position, Persistent.positions] using vertex .right
    · simpa [clockPoint, held_position, Persistent.positions] using vertex .corner
  have reachable : fresh ∈ generated frame.domain := fun _ contains closed =>
    (positions_constructible s (() :: ms) (endpoint _ (Ruler.tip _))) _ (seedHeld.trans contains) closed
  obtain ⟨extended, run, p, here⟩ := (Frame.reachable_iff frame fresh).mpr reachable
  exact ⟨extended, p, run, here, fun later keep old q placed =>
    later.unique (placed.trans ((old p).trans here).symm)⟩

end RelationalTime.Clock.ReturnMarkers
