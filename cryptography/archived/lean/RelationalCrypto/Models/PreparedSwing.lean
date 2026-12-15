import RelationalCrypto.Observer.PreparedSwing
import RelationalCrypto.Models.IntersectionPlacement
import RelationalCrypto.Models.Communication

/-! Verify the three transported segments, the placement choices, and the final
question on an arbitrary valid opening. -/
namespace RelationalCrypto.ChordSwing
open RelationalSpace Intersections QuadraticTower IntersectionPlacement RelationalTime

/-- Public setup in §5.3, allowing either orientation. -/
structure QuarterReference (o b front back : Pair ℝ) : Prop where
  radius : 0 < distanceSq b o
  onCircle : distanceSq front o = distanceSq b o
  bisects : distanceSq front b = distanceSq front (opposite o b)
  antipode : back = opposite o front

noncomputable def referenceLeft (o b front : Pair ℝ) := decide (0 < det (diff b o) (diff front o))

noncomputable def quarterImage (o b front y : Pair ℝ) :=
  applyTurn o y 0 (if referenceLeft o b front then Real.sqrt (1/3) else -Real.sqrt (1/3))

theorem quarter_distances {o b f back : Pair ℝ} (ref : QuarterReference o b f back) (y : Pair ℝ) :
    let z := quarterImage o b f y
    det (diff b o) (diff f o) ≠ 0 ∧ distanceSq z o = distanceSq y o ∧
      distanceSq z b = distanceSq y back ∧ distanceSq z f = distanceSq y b := by
  let v := if referenceLeft o b f then Real.sqrt (1/3) else -Real.sqrt (1/3)
  let rot (x : Pair ℝ) := applyTurn o x 0 v
  have sq : 3*v^2 = 1 := by
    have hs := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 1/3)
    unfold v
    split <;> (try rw [neg_sq]) <;> linarith only [hs]
  have unit : (0:ℝ)^2 + 3*v^2 = 1 := by simpa using sq
  have front : f = rot b := by
    simpa [rot,v,referenceLeft] using reference_quarter o b f ref.radius ref.onCircle ref.bisects
  have center : rot o = o := by simp [rot,applyTurn,diff]
  have rotateBack : rot back = b := by
    rw [ref.antipode, front]
    simp only [opposite,rot,compose,mul_zero,add_zero,zero_add,sub_zero,mul_neg_one,neg_zero,zero_mul]
    rw [show 0 - 3 * -v * v = 1 by nlinarith only [sq]]
    ext <;> simp [applyTurn,diff]
  change _ ∧ distanceSq (rot y) o = _ ∧ distanceSq (rot y) b = _ ∧ distanceSq (rot y) f = _
  have orient := orientation_turn o b 0 v
  change det (diff b o) (diff (rot b) o) = _ at orient
  rw [← front] at orient
  refine ⟨orient.trans_ne (mul_ne_zero (mul_ne_zero (by norm_num) ref.radius.ne') (by
    intro zero; rw [zero] at sq; norm_num at sq)), ?_, ?_, ?_⟩
  · exact (congrArg (distanceSq (rot y)) center.symm).trans (rigid o y o unit)
  · exact (congrArg (distanceSq (rot y)) rotateBack.symm).trans (rigid o y back unit)
  · exact (congrArg (distanceSq (rot y)) front).trans (rigid o y b unit)

theorem quarterRecord_spec (s : Frame M) (o b f back y : s.Point)
    (ref : QuarterReference (s.pos o) (s.pos b) (s.pos f) (s.pos back)) :
    ∃ mark, quarterRecord s.ops s.catalog o b f back y = some mark ∧
      coords s.interp mark = quarterImage (s.pos o) (s.pos b) (s.pos f) (s.pos y) := by
  obtain ⟨frame, ho, hb, hf⟩ := quarter_distances ref (s.pos y)
  exact Communication.locate_exact s.interp _ _ _ _ _ _ _ frame
    ((separation_val s.interp _ _).trans ho.symm)
    ((separation_val s.interp _ _).trans hb.symm)
    ((separation_val s.interp _ _).trans hf.symm)

/-- Every valid opening gives a finite program for the quarter marker and both
endpoints, including when the marker or an endpoint was already present. -/
theorem prepareSwing_spec (s : Frame M) (o b f back y p q : s.Point)
    (ref : QuarterReference (s.pos o) (s.pos b) (s.pos f) (s.pos back))
    (circle : distanceSq (s.pos y) (s.pos o) = distanceSq (s.pos b) (s.pos o))
    (opening : Opening (distanceSq (s.pos b) (s.pos o)) (distanceSq (s.pos p) (s.pos q))) :
    let left := referenceLeft (s.pos o) (s.pos b) (s.pos f)
    let side := result (s.pos o) (s.pos y) (distanceSq (s.pos b) (s.pos o)) (distanceSq (s.pos p) (s.pos q))
    ∃ code hits, prepareSwing s.ops s.catalog o b f back y p q = some code ∧
      Places s.pos code (quarterImage (s.pos o) (s.pos b) (s.pos f) (s.pos y) :: hits) ∧
      ∀ z, z ∈ hits ↔ z = side left ∨ z = side (!left) := by
  intro left side
  obtain ⟨marker, found, atQuarter⟩ := quarterRecord_spec s o b f back y ref
  let l := Locus.circle o o b
  let k := Locus.circle y p q
  have distinct {a b : Pair ℝ} (lt : 0 < distanceSq a b) : a ≠ b := by
    rintro rfl; simp [distanceSq,diff,form] at lt
  have db : distanceSq (s.pos o) (s.pos b) = distanceSq (s.pos b) (s.pos o) := by
    dsimp [distanceSq,form,diff]; ring
  have ok : Admissible (l.map s.pos) (k.map s.pos) :=
    ⟨(distinct ref.radius).symm, distinct opening.positive, Or.inl (distinct (circle.trans_gt ref.radius))⟩
  have available := candidates_available s.interp (l.map s.catalog.address) (k.map s.catalog.address)
  rw [map_map,map_map] at available
  obtain ⟨cs, made⟩ := available.mpr ok
  obtain ⟨positive, allHits⟩ := candidates_spec s.interp _ _ cs made
  let J := adjoinValues cs.radicand s.interp positive
  let lifted := s.catalog.map (lift s.ops)
  let xs := lift s.ops marker :: cs.points
  let code := compile (adjoin s.ops cs.radicand) lifted xs
  have old : coords J ∘ lifted.address = s.pos := by
    funext a; exact coords_lift s.interp _ positive _
  refine ⟨code, cs.points.map (coords J), ?_, ?_, ?_⟩
  · change candidates s.ops (.circle _ _ _) (.circle _ _ _) = some cs at made
    simp only [prepareSwing,found,made]
    rfl
  · have checked := compile_places J lifted xs
    rw [old] at checked
    change Places s.pos code (xs.map (coords J)) at checked
    have markPos := (coords_lift s.interp _ positive marker).trans atQuarter
    exact (congrArg (fun z => Places s.pos code (z :: cs.points.map (coords J))) markPos).mp checked
  · intro z
    rw [show z ∈ cs.points.map (coords J) ↔ _ from (allHits z).symm]
    change distanceSq z (s.pos o) = distanceSq (s.pos o) (s.pos b) ∧
      distanceSq z (s.pos y) = distanceSq (s.pos p) (s.pos q) ↔ _
    rw [db]
    exact swing_hits opening circle left z

/-- Once the placements have run, the observer obtains the requested endpoint
with exactly one strict inspection. Its physical comparison is the ranking
established by those placements. -/
theorem finishSwing_spec {M} {initial : List M} (out : Output initial) (C : Comparison (Ruler.Point out.steps))
    (pos : Ruler.Point out.steps → Pair ℝ) (inj : Function.Injective pos)
    (agrees : ∀ p q, C.lt p q ↔ geometricLess pos p q) {o b f y : Pair ℝ} {D len : ℝ}
    (opening : Opening D len) (circle : distanceSq y o = D) {hits} (forward : Bool)
    (placed : out.points.map pos = quarterImage o b f y :: hits)
    (endpoints : ∀ z, z ∈ hits ↔ z = result o y D len (referenceLeft o b f) ∨ z = result o y D len (!referenceLeft o b f)) :
    ∃ w, (finishSwing out C forward).1 = some w ∧
      pos w = result o y D len (if forward then referenceLeft o b f else !referenceLeft o b f) ∧
      ((finishSwing out C forward).2.map Prod.fst) = [.less] := by
  obtain ⟨marker, rest, entries, markPos, restPos⟩ := List.map_eq_cons_iff.mp placed
  obtain ⟨a,b',two,order⟩ := pair_of_hits rest pos inj _ _
    (swing_separated opening circle _) (fun z => restPos ▸ endpoints z)
  refine ⟨selectByMarker C a b' marker forward, ?_,
    selection_of_order C pos (fun _ _ _ _ => agrees _ _) _ _ _ opening circle _ _ markPos order, ?_⟩ <;>
    simp [finishSwing, entries, EvaluationCost.selectScanned, two, selectionTree, selectByMarker,
      InspectionTree.run, InspectionTree.evaluate]

/-- End to end from actual §3 presentations. The final comparison exists
in the post-creation stock, preserves the initial drawing, and works for both
signs. The placement instructions are computed before that comparison. -/
theorem swing_from_presentations [DecidableEq P] {a sep : P} {words}
    {o b f back y p q : Pair ℝ} (messages : List.Forall₂ (Presents a sep) words [o,b,f,back,y,p,q])
    (ref : QuarterReference o b f back) (circle : distanceSq y o = distanceSq b o)
    (opening : Opening (distanceSq b o) (distanceSq p q)) :
    ∃ packet, fromPresentations a sep words = some packet ∧
      ∃ (pos : Ruler.Point packet.place.steps → Pair ℝ) (C : Comparison (Ruler.Point packet.place.steps)),
        Function.Injective pos ∧ (∀ u v, C.lt u v ↔ packet.place.ranks u v = true) ∧
        ∀ forward, ∃ w, (finishSwing packet.place C forward).1 = some w ∧
          pos w = result o y (distanceSq b o) (distanceSq p q)
            (if forward then referenceLeft o b f else !referenceLeft o b f) ∧
          ((finishSwing packet.place C forward).2.map Prod.fst) = [.less] := by
  obtain ⟨d,loaded,I,unique,positions⟩ := Drawing.load_realizes messages Drawing.seed_realizes
  let s : Frame Unit := ⟨_, d.ops, I, d.catalog, unique⟩
  change d.inputs.map s.pos = [q,p,y,back,f,b,o] at positions
  obtain ⟨ql,_,input,hq,rest⟩ := List.map_eq_cons_iff.mp positions
  obtain ⟨pl,_,rfl,hp,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨yl,_,rfl,hy,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨bl,_,rfl,hback,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨fl,_,rfl,hf,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨base,_,rfl,hb,rest⟩ := List.map_eq_cons_iff.mp rest
  obtain ⟨ol,_,rfl,ho,_⟩ := List.map_eq_cons_iff.mp rest
  subst o b f back y p q
  obtain ⟨code,hits,ready,choices,sides⟩ := prepareSwing_spec s ol base fl bl yl pl ql ref circle opening
  let packet : Prepared := ⟨d,code⟩
  refine ⟨packet, ?_, ?_⟩
  · have prepared : prepareDrawing d = some code := by simpa only [prepareDrawing,input] using ready
    simp [fromPresentations,loaded,prepared,packet]
  · obtain ⟨pos,inj,_,made,ranks⟩ := choices.run_spec unique (less d.ops d.catalog) (less_iff I d.catalog)
    let initial := comparison I d.catalog unique
    obtain ⟨C,acts,_⟩ := choices.preservesRanking unique initial (less_iff I d.catalog)
    change ∀ u v, C.lt u v ↔ packet.place.ranks u v = true at acts
    exact ⟨pos,C,inj,acts,fun forward => finishSwing_spec packet.place C pos inj
      (fun u v => (acts u v).trans (ranks u v)) opening circle forward made sides⟩

end RelationalCrypto.ChordSwing
