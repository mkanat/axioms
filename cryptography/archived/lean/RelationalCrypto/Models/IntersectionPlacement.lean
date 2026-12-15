import RelationalCrypto.Observer.IntersectionPlacement
import RelationalCrypto.Models.SwingInspections
import RelationalCrypto.Models.PositionRecord

/-! Verification of the identities and rank choices in every placement instruction,
including intermediate creations at an intersection with two fresh endpoints. -/

namespace RelationalCrypto.IntersectionPlacement
open RelationalSpace Intersections QuadraticTower EvaluationCost

theorem tabulate_spec (s : Catalog M (Pair C)) (A : Arithmetic C) (p q : Difference s.Point) :
    read (tabulate s A) p q = less A s p q := by
  let ds := (heldPoints s.steps).flatMap fun a => (heldPoints s.steps).map fun b => (a,b)
  have allPairs (u : Difference s.Point) : u ∈ ds :=
    List.mem_flatMap.mpr ⟨u.1, heldPoints_complete _ _, List.mem_map.mpr ⟨u.2, heldPoints_complete _ _, rfl⟩⟩
  apply Bool.eq_iff_iff.mpr
  change (ds.flatMap fun a => (ds.filter fun b => less A s a b).map fun b => (a,b)).contains (p,q) = true ↔ _
  rw [List.contains_iff_mem]
  constructor
  · intro member
    obtain ⟨a, _, h⟩ := List.mem_flatMap.mp member
    obtain ⟨b, keep, eq⟩ := List.mem_map.mp h
    obtain ⟨rfl, rfl⟩ := Prod.mk.inj eq
    exact (List.mem_filter.mp keep).2
  · intro h
    exact List.mem_flatMap.mpr ⟨p, allPairs p, List.mem_map.mpr ⟨q, List.mem_filter.mpr ⟨allPairs q,h⟩, rfl⟩⟩

/-- Running the explicit Axiom 2/5 instructions gives exactly the old
identities, returned identities and comparison table of the record catalog.
This applies at each prefix, including when an output already exists. -/
theorem compile_executes (A : Arithmetic C) (s : Catalog M (Pair C)) (xs : List (Pair C)) :
    let placed := s.insertAll (same A) xs
    (compile A s xs).run (less A s) =
      ⟨placed.stage.steps,less A placed.stage,placed.old,placed.points⟩ := by
  induction xs generalizing s with
  | nil => rfl
  | cons x xs ih =>
    cases found : Ruler.findPoint s.steps (fun p => same A (s.address p) x) with
    | some p =>
      have here : s.insert (same A) x = ⟨s,id,p⟩ := by simp [Catalog.insert,found]
      simp only [compile,found,Instructions.run,Catalog.insertAll]
      rw [here,ih s]; rfl
    | none =>
      let t := extend s x
      have here : s.insert (same A) x = ⟨t,some,none⟩ := by simp [Catalog.insert,found,t,extend]
      have table : read (s := s.mark :: s.steps) (tabulate t A) = less A t := funext fun p => funext fun q => tabulate_spec t A p q
      simp only [compile,found,Instructions.run,Catalog.insertAll]
      rw [here]
      let birth (out : Output t.steps) : Output s.steps :=
        ⟨out.steps,out.ranks,out.old ∘ some,out.old none :: out.points⟩
      exact congrArg birth ((congrArg (compile A t xs).run table).trans (ih t))

def geometricLess (atPoint : P → Pair ℝ) (p q : Difference P) :=
  distanceSq (atPoint p.1) (atPoint p.2) < distanceSq (atPoint q.1) (atPoint q.2)

/-- At every birth the position is fresh and the whole chosen ranking agrees
with the plane on both new and old differences. At every reuse the indicated
creation has the requested position. -/
inductive Places {mark : M} : {s : List M} → (Ruler.Point s → Pair ℝ) →
    Instructions mark s → List (Pair ℝ) → Prop where
  | done (atPoint) : Places atPoint .done []
  | reuse {atPoint : Ruler.Point s → Pair ℝ} {p rest xs} :
      Places atPoint rest xs → Places atPoint (.reuse p rest) (atPoint p :: xs)
  | create {atPoint : Ruler.Point s → Pair ℝ} {x ranks rest xs} :
      x ∉ Set.range atPoint →
      (∀ p q, read (s := mark :: s) ranks p q = true ↔ geometricLess (fun z : Option (Ruler.Point s) => z.elim x atPoint) p q) →
      Places (fun z : Option (Ruler.Point s) => z.elim x atPoint) rest xs →
      Places atPoint (.create ranks rest) (x :: xs)

theorem compile_places {A : Arithmetic C} (I : Interpretation A) (s : Catalog M (Pair C))
    (xs : List (Pair C)) :
    Places (coords I ∘ s.address) (compile A s xs) (xs.map (coords I)) := by
  induction xs generalizing s with
  | nil => exact .done _
  | cons x xs ih =>
    cases found : Ruler.findPoint s.steps (fun p => same A (s.address p) x) with
    | some p =>
      have samePos := (same_iff I _ _).mp (Ruler.find_some _ _ _ found)
      simp only [compile, found, List.map_cons]
      rw [← samePos]
      exact .reuse (ih s)
    | none =>
      let next := extend s x
      let pos := fun p : Option s.Point => p.elim (coords I x) (coords I ∘ s.address)
      have position : (coords I ∘ next.address) = pos := by funext p; cases p <;> rfl
      simp only [compile, found, List.map_cons]
      apply Places.create
      · rintro ⟨p, hp⟩
        have yes := (same_iff I _ _).mpr hp
        rw [Ruler.find_none _ _ found p] at yes
        contradiction
      · intro p q
        change read (tabulate next A) p q = true ↔ geometricLess pos p q
        rw [tabulate_spec next A p q]
        rw [← position]
        exact less_iff I next p q
      · change Places pos (compile A next xs) _
        rw [← position]
        exact ih next

/-- Executing the identity instructions gives an injectively placed finite
drawing, the required output list, and a correct final comparison table. -/
theorem Places.run_spec {mark : M} {s : List M} {atPoint : Ruler.Point s → Pair ℝ}
    {code : Instructions mark s} {xs} (h : Places atPoint code xs)
    (unique : Function.Injective atPoint) (before : Difference (Ruler.Point s) → Difference (Ruler.Point s) → Bool)
    (oldRanks : ∀ p q, before p q = true ↔ geometricLess atPoint p q) :
    let out := code.run before
    ∃ pos : Ruler.Point out.steps → Pair ℝ, Function.Injective pos ∧
      (∀ p, pos (out.old p) = atPoint p) ∧ out.points.map pos = xs ∧
      ∀ p q, out.ranks p q = true ↔ geometricLess pos p q := by
  induction h with
  | done => exact ⟨_, unique, fun _ => rfl, rfl, oldRanks⟩
  | reuse rest ih =>
    obtain ⟨pos, inj, old, outputs, ranks⟩ := ih unique before oldRanks
    exact ⟨pos, inj, old, congrArg₂ List.cons (old _) outputs, ranks⟩
  | @create s atPoint x ranks rest xs fresh assigned placed ih =>
    have inj : Function.Injective (fun p : Option (Ruler.Point s) => p.elim x atPoint) := by
      intro p q h
      cases p <;> cases q
      · rfl
      · exact False.elim (fresh ⟨_, h.symm⟩)
      · exact False.elim (fresh ⟨_, h⟩)
      · exact congrArg some (unique h)
    obtain ⟨pos, distinct, old, outputs, final⟩ := ih inj _ assigned
    exact ⟨pos, distinct, fun p => old (some p), congrArg₂ List.cons (old none) outputs, final⟩

/-- The table supplies both decisions of Axiom 4, with the coherence
conditions of space §2.1. Coordinates certify the decisions. -/
private noncomputable def certified (pos : P → Pair ℝ) (unique : Function.Injective pos)
    (test : Difference P → Difference P → Bool)
    (agrees : ∀ p q, test p q = true ↔ geometricLess pos p q) : Comparison P :=
  let model := Comparison.ofMeasure (fun p : Difference P => distanceSq (pos p.1) (pos p.2))
    (by intro a b; dsimp [distanceSq,form,diff]; ring)
    (by intros; simp [distanceSq,form,diff])
    (by
      intro a b ne
      simpa [distanceSq,form,diff] using
        form_pos (diff (pos a) (pos b)) (fun h => ne (unique ((diff_zero_iff _ _).mp h))))
  Comparison.ofDecision test model agrees (fun _ _ => instDecidableAnd)

/-- The executed table realizes Axiom 5 in the shared interface. In
particular the old strict comparisons and ties both persist. -/
theorem Places.preservesRanking {mark : M} {s : List M} {pos : Ruler.Point s → Pair ℝ}
    {code : Instructions mark s} {xs} (h : Places pos code xs) (unique : Function.Injective pos)
    (before : Comparison (Ruler.Point s)) (old : ∀ p q, before.lt p q ↔ geometricLess pos p q) :
    let out := code.run (fun p q => @decide _ (before.decidableLt p q))
    ∃ after : Comparison (Ruler.Point out.steps),
      (∀ p q, after.lt p q ↔ out.ranks p q = true) ∧ after.PreservesRanking before out.old := by
  let test := fun p q => @decide _ (before.decidableLt p q)
  let : DecidableRel before.lt := before.decidableLt
  obtain ⟨placed, inj, retained, _, ranks⟩ := h.run_spec unique test (fun p q => decide_eq_true_iff.trans (old p q))
  refine ⟨certified placed inj _ ranks, fun _ _ => Iff.rfl, ?_⟩
  intro a b c d
  apply (ranks _ _).trans
  rw [old]
  change distanceSq (placed ((code.run test).old a)) (placed ((code.run test).old b)) <
    distanceSq (placed ((code.run test).old c)) (placed ((code.run test).old d)) ↔ _
  rw [retained, retained, retained, retained]
  rfl

/-- For every admissible pair of loci, the emitted program itself contains
separate Axiom 2/5 instructions for all missing endpoints. Verification
covers line–line, line–circle, circle–circle, tangencies, and misses. -/
theorem intersection_places (s : Frame M) (l k : Locus s.Point)
    (ok : Admissible (l.map s.pos) (k.map s.pos)) :
    ∃ code xs, intersection s.ops s.catalog l k = some code ∧ Places s.pos code xs ∧
      ∀ z, z ∈ xs ↔ Incident (l.map s.pos) z ∧ Incident (k.map s.pos) z := by
  obtain ⟨i,hl,hr⟩ := (s.can_step l k).mpr ok
  have performed := i.performed
  rw [hl,hr] at performed
  cases found : candidates s.ops (l.map s.catalog.address) (k.map s.catalog.address) with
  | none => simp [construct, found] at performed
  | some cs =>
    obtain ⟨positive, exactHits⟩ := candidates_spec s.interp _ _ cs found
    let J := adjoinValues cs.radicand s.interp positive
    let lifted := s.catalog.map (lift s.ops)
    have pos : coords J ∘ lifted.address = s.pos := by
      funext p
      exact coords_lift s.interp _ positive _
    refine ⟨compile (adjoin s.ops cs.radicand) lifted cs.points, cs.points.map (coords J), by unfold intersection; rw [found]; rfl, ?_, ?_⟩
    · rw [← pos]
      exact compile_places J lifted cs.points
    · intro z
      simpa only [map_map, Frame.pos] using (exactHits z).symm

open Communication

/-- The list gives the positions of the actual input labels, newest first. -/
def Drawing.Realizes (d : Drawing) (xs : List (Pair ℝ)) : Prop :=
  ∃ I : Interpretation d.ops, Function.Injective (coords I ∘ d.catalog.address) ∧
    d.inputs.map (coords I ∘ d.catalog.address) = xs

theorem Drawing.seed_realizes : Drawing.seed.Realizes [] :=
  ⟨Frame.seed.interp, Frame.seed.unique, rfl⟩

/-- The wire carries an ordered sequence of recognizable creations. The
interpretation of the decoded description belongs to the proof. -/
def Presents [DecidableEq P] (mark separator : P) (word : List P) (x : Pair ℝ) : Prop :=
  ∃ ts record, PositionMessage.observe mark separator word = some ts ∧
    PositionMessage.decode ts = some record ∧ Describes Frame.seed.interp.val record x

theorem present_generated [DecidableEq P] (a b : P) (distinct : a ≠ b)
    {x : Pair ℝ} (reachable : x ∈ generated Frame.seed.domain) :
    ∃ word, Presents a b word x := by
  obtain ⟨record, spec⟩ := generated_has_description reachable
  let ts := PositionMessage.encode record
  exact ⟨PositionMessage.present a b ts, ts, record, PositionMessage.observe_present _ _ distinct _,
    PositionMessage.decode_encode _, spec⟩

theorem Drawing.accept_realizes [DecidableEq P] {d : Drawing} {xs} (before : d.Realizes xs)
    {a b : P} {word x} (message : Presents a b word x) :
    ∃ next, d.accept a b word = some next ∧ next.Realizes (x :: xs) := by
  obtain ⟨I, unique, held⟩ := before
  obtain ⟨ts, record, seen, decoded, spec⟩ := message
  obtain ⟨out, ran, J, inj, old, here⟩ := replay_exact (D := RatioPlane.Record Unit) spec I d.catalog unique _ (readMarks_val I)
  refine ⟨⟨_, out.ops, out.catalog, out.point :: d.inputs.map out.old⟩, ?_, J, inj, ?_⟩
  · simp [Drawing.accept, seen, decoded]
    rw [ran]
    rfl
  · change coords J (out.catalog.address out.point) :: (d.inputs.map out.old).map _ = x :: xs
    rw [here, ← held, List.map_map]
    exact congrArg (x :: ·) (List.map_congr_left fun p _ => old p)

theorem Drawing.load_realizes [DecidableEq P] {a b : P} {words xs}
    (messages : List.Forall₂ (Presents a b) words xs) {d : Drawing} {prior} (before : d.Realizes prior) :
    ∃ loaded, d.load a b words = some loaded ∧ loaded.Realizes (xs.reverse ++ prior) := by
  induction messages generalizing d prior with
  | nil => exact ⟨d, rfl, before⟩
  | cons head tail ih =>
    obtain ⟨next, accepted, state⟩ := accept_realizes before head
    obtain ⟨loaded, loadedWords, correct⟩ := ih state
    exact ⟨loaded, by simpa [Drawing.load, List.foldlM_cons, accepted] using loadedWords,
      by simpa using correct⟩

/-- Load both circle settings from actual presentations and obtain the
placement choices for exactly their common positions. Repeated roles may
refer to the same creation. -/
theorem circles_from_presentations [DecidableEq P] {a b : P} {words}
    {o p q c u v : Pair ℝ} (messages : List.Forall₂ (Presents a b) words [o,p,q,c,u,v])
    (ok : Admissible (.circle o p q) (.circle c u v)) :
    ∃ d, Drawing.seed.load a b words = some d ∧
      ∃ (I : Interpretation d.ops), ∃ code xs, Function.Injective (coords I ∘ d.catalog.address) ∧
        d.circleInstructions = some code ∧ Places (coords I ∘ d.catalog.address) code xs ∧
        ∀ z, z ∈ xs ↔ Incident (.circle o p q) z ∧ Incident (.circle c u v) z := by
  obtain ⟨d, loaded, I, unique, positions⟩ := Drawing.load_realizes messages Drawing.seed_realizes
  let s : Frame Unit := ⟨_, d.ops, I, d.catalog, unique⟩
  change d.inputs.map s.pos = [v,u,c,q,p,o] at positions
  obtain ⟨vl, vs, input, hv, rest⟩ := List.map_eq_cons_iff.mp positions
  obtain ⟨ul, us, rfl, hu, rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨cl, cs, rfl, hc, rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨ql, qs, rfl, hq, rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨pl, ps, rfl, hp, rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨ol, _, rfl, ho, _⟩ := List.map_eq_cons_iff.mp rest
  subst o p q c u v
  obtain ⟨code,xs,ran,placed,hits⟩ := intersection_places s (.circle ol pl ql) (.circle cl ul vl) ok
  exact ⟨d, loaded, I, code, xs, unique, by simpa only [Drawing.circleInstructions, input] using ran, placed, hits⟩

end RelationalCrypto.IntersectionPlacement
