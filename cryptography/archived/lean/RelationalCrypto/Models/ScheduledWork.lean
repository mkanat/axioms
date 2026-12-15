import RelationalCrypto.Models.ScheduledSwing

/-! A uniform inspection upper bound for the signed swing that receives its
seven positions on the public seed. Sizes appear only in the work proof. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.ChordSwing.Scheduled
open Intersections QuadraticTower EvaluationCost IntersectionPlacement Communication

theorem insert_size (s : Catalog M A) (same : A → A → Bool) (x : A) :
    (s.insert same x).stage.steps.length ≤ s.steps.length + 1 := by
  unfold Catalog.insert
  split <;> simp

private theorem insertAll_size (s : Catalog M A) (same : A → A → Bool) (xs : List A) :
    (s.insertAll same xs).stage.steps.length ≤ s.steps.length + xs.length := by
  induction xs generalizing s with
  | nil => simp [Catalog.insertAll]
  | cons x xs ih =>
    have first := insert_size s same x
    have tail := ih (s.insert same x).stage
    simp only [Catalog.insertAll,List.length_cons]
    omega

private theorem replay_size {D C M : Type} (desc : Description D) (A : Arithmetic C)
    (s : Catalog M (Pair C)) (read : D → C) (out : Copy s)
    (ran : replay desc A s read = some out) : out.catalog.steps.length ≤ s.steps.length + 1 := by
  induction desc generalizing C with
  | point p =>
    simp only [replay,Option.some.injEq] at ran
    subst out; exact insert_size s _ _
  | radical r rest ih =>
    simp only [replay] at ran
    split at ran
    · cases attempt : replay rest (adjoin A (read r)) (s.map (lift A)) (fun z => (read z.1,read z.2)) with
      | none => simp [attempt] at ran
      | some next =>
        simp [attempt] at ran
        subst out
        exact ih _ _ _ next attempt
    · contradiction

private theorem accept_size [DecidableEq P] (d e : Drawing) (a b : P) (word : List P)
    (ok : d.accept a b word = some e) : e.catalog.steps.length ≤ d.catalog.steps.length + 1 := by
  unfold Drawing.accept at ok
  cases obs : PositionMessage.observe a b word with
  | none => simp [obs] at ok
  | some ts =>
    cases dec : PositionMessage.decode ts with
    | none => simp [obs,dec] at ok
    | some record =>
      cases made : replay record d.ops d.catalog (readMarks d.ops) with
      | none => simp [obs,dec,made] at ok
      | some out =>
        simp [obs,dec,made] at ok
        subst e
        exact replay_size _ _ _ _ _ made

private theorem load_size [DecidableEq P] (d e : Drawing) (a b : P) (ws : List (List P))
    (ok : d.load a b ws = some e) : e.catalog.steps.length ≤ d.catalog.steps.length + ws.length := by
  induction ws generalizing d with
  | nil => simp [Drawing.load] at ok; subst e; simp
  | cons w ws ih =>
    cases first : d.accept a b w with
    | none => simp [Drawing.load, List.foldlM_cons,first] at ok
    | some t =>
      have tail : t.load a b ws = some e := by simpa [Drawing.load,List.foldlM_cons,first] using ok
      have := accept_size _ _ _ _ _ first
      have := ih t tail
      simp only [List.length_cons]; omega

private theorem roots_size (A : Arithmetic C) (a b c : C) : (roots A a b c).length ≤ 2 := by
  dsimp only [roots]
  split
  · simp
  · split <;> simp

private theorem lineCircle_size (A : Arithmetic C) (p d o : Pair C) (r : C) :
    (lineCircle A p d o r).points.length ≤ 2 := by
  unfold lineCircle
  simp only [List.length_map]
  apply roots_size

private theorem lineLine_size (A : Arithmetic C) (p d q e : Pair C) (cs : Candidates C)
    (found : lineLine A p d q e = some cs) : cs.points.length ≤ 2 := by
  dsimp only [lineLine] at found
  split at found
  · cases found; simp
  · split at found
    · cases found; simp [miss]
    · contradiction

private theorem circleCircle_size (A : Arithmetic C) (p q : Pair C) (r s : C) (cs : Candidates C)
    (found : circleCircle A p q r s = some cs) : cs.points.length ≤ 2 := by
  dsimp only [circleCircle] at found
  split at found
  · cases found; apply lineCircle_size
  · split at found
    · cases found; simp [miss]
    · contradiction

private theorem candidates_size (A : Arithmetic C) (l k : Locus (Pair C)) (cs : Candidates C)
    (found : candidates A l k = some cs) : cs.points.length ≤ 2 := by
  unfold candidates at found
  split at found
  · contradiction
  · cases l <;> cases k
    · exact lineLine_size _ _ _ _ _ _ found
    · cases found; apply lineCircle_size
    · cases found; apply lineCircle_size
    · exact circleCircle_size _ _ _ _ _ _ found

private theorem draw_size (A : Arithmetic C) (s : Catalog M (Pair C)) (old : P → s.Point)
    (l k : Locus s.Point) (out : Stock M P) (got : draw A s old l k = some out) :
    out.catalog.steps.length ≤ s.steps.length + 2 := by
  cases candidate : candidates A (l.map s.address) (k.map s.address) with
  | none => simp [draw,construct,candidate] at got
  | some cs =>
    let placed := (s.map (lift A)).insertAll (same (adjoin A cs.radicand)) cs.points
    have step : construct A s l k = some ⟨cs.radicand,placed⟩ := by simp [construct,candidate,placed]
    cases pair : distinctPair placed.points with
    | none => simp [draw,step,pair] at got
    | some ab =>
      obtain ⟨a,b⟩ := ab
      simp [draw,step,pair] at got
      subst out
      exact (insertAll_size _ _ _).trans (Nat.add_le_add_left (candidates_size _ _ _ _ candidate) _)

theorem prepareStock_size (A : Arithmetic C) (s : Catalog M (Pair C)) (o b back y p q : s.Point)
    (out : Stock M s.Point) (got : prepareStock A s o b back y p q = some out) :
    out.catalog.steps.length ≤ s.steps.length + 8 := by
  unfold prepareStock at got
  cases first : draw A s id (.circle o o b) (.circle y p q) with
  | none => simp [first] at got
  | some t =>
    have n₁ := draw_size _ _ _ _ _ _ first
    by_cases base : y = b
    · simp only [first,bind,Option.bind,ite_eq_left base,pure,Option.some.injEq] at got
      subst out; omega
    · simp only [first,bind,Option.bind,ite_eq_right base] at got
      split at got
      · contradiction
      next u found =>
        have n₂ := draw_size _ _ _ _ _ _ found
        dsimp only at got
        split at got
        · contradiction
        next v axis =>
          have n₃ := draw_size _ _ _ _ _ _ axis
          dsimp only at got
          split at got
          · cases got; omega
          · have n₄ := draw_size _ _ _ _ _ _ got
            omega

theorem held_size (steps : List M) : (heldPoints steps).length = steps.length + 1 := by
  induction steps with
  | nil => rfl
  | cons x xs ih => simp [heldPoints,ih]

/-- Each successfully received position adds at most one creation to the
three-point seed, regardless of the size of its description. -/
theorem loaded_stock_bound [DecidableEq P] (a b : P) (words : List (List P)) (d : Drawing)
    (got : Drawing.seed.load a b words = some d) :
    (heldPoints d.catalog.steps).length ≤ 3 + words.length := by
  have bound := load_size _ _ a b words got
  change d.catalog.steps.length ≤ 2 + words.length at bound
  rw [held_size]; omega

/-- Seven presented positions can add at most seven creations to the three
seed vertices. Four intersections can add at most eight more. -/
theorem receive_stock_bound [DecidableEq P] {a b : P} {words : List (List P)} {r : Reading Unit}
    (seven : words.length = 7) (ok : receive a b words = some r) : (heldPoints r.steps).length ≤ 18 := by
  unfold receive at ok
  cases loaded : Drawing.seed.load a b words with
  | none => simp [loaded] at ok
  | some d =>
    have bound := load_size _ _ _ _ _ loaded
    rw [seven] at bound
    change d.catalog.steps.length ≤ 2 + 7 at bound
    simp only [loaded] at ok
    split at ok
    next q p y back front base o rest _ =>
      unfold prepare at ok
      split at ok
      · contradiction
      next t ready =>
        have n := prepareStock_size _ _ _ _ _ _ _ _ _ ready
        cases ok
        rw [held_size]; change t.catalog.steps.length + 1 ≤ 18; omega
    · contradiction

/-- Uniform for the specified receiver on the seed, independently of the
presented positions, the lengths of their descriptions, and the swing sign. -/
theorem receive_inspection_bound [DecidableEq P] {a b : P} {words} {o base f back y p q : Pair ℝ}
    (messages : List.Forall₂ (Presents a b) words [o,base,f,back,y,p,q])
    (ref : QuarterReference o base f back) (circle : distanceSq y o = distanceSq base o)
    (opening : Opening (distanceSq base o) (distanceSq p q)) :
    ∃ r, receive a b words = some r ∧ ∃ pos C, r.Verifies o base f y p q pos C ∧
      ∀ forward, (r.run C forward).questions.length ≤ 145 := by
  obtain ⟨r,received,pos,C,verified⟩ := receive_correct messages ref circle opening
  have size := receive_stock_bound (by simpa using messages.length_eq) received
  refine ⟨r,received,pos,C,verified,?_⟩
  intro forward
  let run := r.run C forward
  let stock := heldPoints r.steps
  obtain ⟨_,count,cost,_⟩ := verified.2.2 forward
  change run.scans.length = _ at count
  have limit : run.scans.length ≤ 4 := by rw [count]; split <;> (try split) <;> decide
  have upper := (scan_bounds C stock run.scans).2
  have bound : run.scans.length * (2 * stock.length) ≤ 4 * (2 * 18) :=
    Nat.mul_le_mul limit (Nat.mul_le_mul_left 2 size)
  exact cost.trans_le (Nat.add_le_add_right (upper.trans bound) 1)

end RelationalCrypto.ChordSwing.Scheduled
