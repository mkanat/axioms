import RelationalCrypto.Models.CompassProgram

/-! Instantiate the retained-stock program for the fixed and modulated compass
rounds. The bound depends only on the initial stock and the number of rounds. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.CompassProgram
open Intersections CircleCipher ChordSwing EvaluationCost

def Orientation.radius (c : Orientation Location) := distanceSq c.base c.center

noncomputable def effective (f : S → Orientation Location) (x : S → Location) (keys : K → Location)
    (r : Round S K) : Location :=
  match r.nonce with
  | none => keys r.anchor
  | some i => adjusted (f i).center (f r.driver).center (keys r.anchor) (x i)

noncomputable def advance [DecidableEq S] (f : S → Orientation Location) (x : S → Location)
    (keys : K → Location) (r : Round S K) (forward : Bool) (i : S) :=
  let swing y := moved (f r.target) y (x r.driver) (effective f x keys r) forward
  if i = r.target then swing (swing (x i)) else x i

noncomputable def roundsValue [DecidableEq S] (f : S → Orientation Location) (keys : K → Location)
    (forward : Bool) : List (Round S K) → (S → Location) → S → Location
  | [], x => x
  | r :: rs, x => roundsValue f keys forward rs (advance f x keys r forward)

private def point (x : Location) : (Set.univ : Set Location) := ⟨x,trivial⟩

private def circle (c : Orientation Location) (valid : c.Valid) : Circle (Set.univ : Set Location) where
  center := point c.center
  base := point c.base
  forward := point c.front
  distinct := by
    intro eq
    have same : c.center = c.base := congrArg Subtype.val eq
    have pos := valid.radius
    simp [same,distanceSq,diff,form] at pos
  oriented := (quarter_distances valid c.base).1

private theorem circle_radius (c : Orientation Location) (valid : c.Valid) : (circle c valid).radiusSq = c.radius := by
  change distanceSq c.center c.base = distanceSq c.base c.center
  dsimp [distanceSq,diff,form]; ring

/-- Translate the current nonce component to the driver's circle, then use the
midpoint with the held interior anchor. This is the paper's Form IV operation. -/
theorem effective_inside (f : S → Orientation Location) (x : S → Location) (keys : K → Location)
    (r : Round S K) (D : ℝ) (valid : ∀ i, (f i).Valid) (radii : ∀ i, (f i).radius = D)
    (boundary : ∀ i, distanceSq (x i) (f i).center = D)
    (inside : distanceSq (keys r.anchor) (f r.driver).center < D) :
    distanceSq (effective f x keys r) (f r.driver).center < D := by
  cases nonce : r.nonce with
  | none => simpa [effective,nonce] using inside
  | some i =>
    let closed : Closed (Set.univ : Set Location) := fun _ _ _ _ _ _ _ _ => trivial
    let c j := circle (f j) (valid j)
    have radius j : (c j).radiusSq = D := (circle_radius _ _).trans (radii j)
    let k : (c r.driver).Interior := ⟨point (keys r.anchor),inside.trans_eq (radius _).symm⟩
    let z : (c i).Boundary := ⟨point (x i),(boundary i).trans (radius _).symm⟩
    let transported := Circle.transport closed (c i) (c r.driver) ((radius i).trans (radius _).symm) z
    have interior := (Circle.modulate closed (c r.driver) k transported).property.trans_eq (radius _)
    simpa only [effective,nonce,Circle.modulate,transported,Circle.transport,Translation.encrypt,c,circle,point,k,z,adjusted] using interior

private theorem moved_on {c : Orientation Location} {y p q : Location} {D : ℝ}
    (h : Opening D (distanceSq p q)) (radius : c.radius = D) (start : distanceSq y c.center = D)
    (forward : Bool) : distanceSq (moved c y p q forward) c.center = D := by
  unfold moved
  change distanceSq (result _ _ c.radius _ _) _ = _
  rw [radius]; exact (result_spec h start _).1

private theorem advance_boundary [DecidableEq S] (f : S → Orientation Location) (x : S → Location)
    (keys : K → Location) (r : Round S K) (forward : Bool) (D : ℝ) (radius : (f r.target).radius = D)
    (on : ∀ i, distanceSq (x i) (f i).center = D)
    (opening : Opening D (distanceSq (x r.driver) (effective f x keys r))) (i : S) :
    distanceSq (advance f x keys r forward i) (f i).center = D := by
  by_cases hit : i = r.target
  · subst i
    simp only [advance,ite_true]
    exact moved_on opening radius (moved_on opening radius (on _) forward) forward
  · simpa only [advance,ite_eq_right hit] using on i

/-- Valid boundary inputs and interior keys suffice at every intermediate
round. Points used by a later swing are the outputs of the earlier program. -/
theorem chain_semantics [DecidableEq S] (rounds : List (Round S K)) (f : S → Orientation Location)
    (keys : K → Location) (D : ℝ) (valid : ∀ i, (f i).Valid) (radii : ∀ i, (f i).radius = D)
    (inside : ∀ r ∈ rounds, distanceSq (keys r.anchor) (f r.driver).center < D)
    (x : S → Location) (boundary : ∀ i, distanceSq (x i) (f i).center = D)
    (localFrame : S → Orientation P) (state : S → P) (anchors : K → P) (pos : P → Location)
    (frameAt : ∀ i, (localFrame i).map pos = f i) (stateAt : ∀ i, pos (state i) = x i)
    (anchorAt : ∀ k, pos (anchors k) = keys k) (outputs : List S) (forward : Bool) :
    let code := chain rounds localFrame state anchors outputs forward
    code.Valid pos ∧ code.values pos = outputs.map (roundsValue f keys forward rounds x) := by
  induction rounds generalizing P x with
  | nil =>
    exact ⟨trivial,by simp [chain,Program.values,List.map_map,Function.comp_def,stateAt,roundsValue]⟩
  | cons r rs ih =>
    let c := f r.target
    let k := effective f x keys r
    let once := moved c (x r.target) (x r.driver) k forward
    let twice := moved c once (x r.driver) k forward
    have rad : c.radius = D := radii _
    have keyInside := effective_inside f x keys r D valid radii boundary (inside r List.mem_cons_self)
    have opening : Opening D (distanceSq (x r.driver) k) := anchor_opening (boundary _) keyInside
    have firstOn : distanceSq once c.center = D := moved_on opening rad (boundary _) forward
    have nextOn := advance_boundary f x keys r forward D rad boundary opening
    have move {Q : Type} (old : P → Q) (key : Q) (atQ : Q → Location)
        (retain : ∀ p, atQ (old p) = pos p) (atKey : atQ key = k) :
        let keep (p : P) := some (some (old p))
        let next i := if i = r.target then none else keep (state i)
        let tail := chain rs (fun i => (localFrame i).map keep) next (keep ∘ anchors) outputs forward
        let code := double ((localFrame r.target).map old) (old (state r.target)) (old (state r.driver)) key forward tail
        code.Valid atQ ∧ code.values atQ = outputs.map (roundsValue f keys forward (r :: rs) x) := by
      intro keep next tail code
      let one := extend atQ once
      let two := extend one twice
      have prev p : two (keep p) = pos p := retain p
      have frame i : ((localFrame i).map keep).map two = f i := by
        rw [← frameAt i]; cases localFrame i; simp [Orientation.map,prev]
      have nextState i : two (next i) = advance f x keys r forward i := by
        by_cases h : i = r.target
        · subst i; simp [next,advance,two,extend,twice,once,c,k]
        · simp only [next,advance,ite_eq_right h,prev,stateAt]
      have anchor j : two ((keep ∘ anchors) j) = keys j := (prev _).trans (anchorAt j)
      have tailSpec := ih (fun r hr => inside r (List.mem_cons_of_mem _ hr))
        _ nextOn _ next _ two frame nextState anchor
      have ref : ((localFrame r.target).map old).map atQ = c := by
        unfold c; rw [← frameAt r.target]; cases localFrame r.target; simp [Orientation.map,retain]
      have ref₂ : (((localFrame r.target).map old).map some).map one = c := by
        rw [← ref]; rfl
      have target : atQ (old (state r.target)) = x r.target := (retain _).trans (stateAt _)
      have driver : atQ (old (state r.driver)) = x r.driver := (retain _).trans (stateAt _)
      have ok : Opening c.radius (distanceSq (x r.driver) k) := rad ▸ opening
      have first := (boundary r.target).trans rad.symm
      have result₁ : moved (((localFrame r.target).map old).map atQ)
          (atQ (old (state r.target))) (atQ (old (state r.driver))) (atQ key) forward = once := by rw [ref,target,driver,atKey]
      have result₂ : moved ((((localFrame r.target).map old).map some).map one)
          (one none) (one (some (old (state r.driver)))) (one (some key)) forward = twice := by
        change moved _ once (atQ _) (atQ key) forward = _
        rw [ref₂,driver,atKey]
      constructor
      · change _ ∧ _ ∧ _ ∧ Program.Valid (.swing _ _ _ _ _ tail) _
        refine ⟨ref ▸ valid _,?_,?_,?_⟩
        · change distanceSq (atQ _) (((localFrame r.target).map old).map atQ).center = (((localFrame r.target).map old).map atQ).radius
          rw [target,ref]; exact first
        · change Opening (((localFrame r.target).map old).map atQ).radius (distanceSq (atQ _) (atQ key))
          rw [ref,driver,atKey]; exact ok
        · rw [result₁]
          change _ ∧ _ ∧ _ ∧ tail.Valid (extend one _)
          refine ⟨ref₂ ▸ valid _,?_,?_,?_⟩
          · change distanceSq once ((((localFrame r.target).map old).map some).map one).center = ((((localFrame r.target).map old).map some).map one).radius
            rw [ref₂]; exact firstOn.trans rad.symm
          · change Opening ((((localFrame r.target).map old).map some).map one).radius (distanceSq (atQ _) (atQ key))
            rw [ref₂,driver,atKey]; exact ok
          · rw [result₂]; exact tailSpec.1
      · change (Program.swing _ _ _ _ _ tail).values (extend atQ _) = _
        rw [result₁]
        change tail.values (extend one _) = _
        rw [result₂]; exact tailSpec.2
    cases nonce : r.nonce with
    | none =>
      simpa only [chain,nonce] using move id (anchors r.anchor) pos (fun _ => rfl)
        (by simpa [k,effective,nonce] using anchorAt r.anchor)
    | some i =>
      let key := adjusted (pos (localFrame i).center) (pos (localFrame r.driver).center) (pos (anchors r.anchor)) (pos (state i))
      have isKey : key = k := by
        have center j : pos (localFrame j).center = (f j).center := congrArg Orientation.center (frameAt j)
        simp [key,k,effective,nonce,center,anchorAt,stateAt]
      simpa only [chain,nonce,Program.Valid,Program.values] using move some none (extend pos key) (fun _ => rfl) isKey

/-- The specified round types keep the driver and any nonce component fixed. -/
def Round.independent (r : Round S K) := r.driver ≠ r.target ∧ ∀ i ∈ r.nonce, i ≠ r.target

private theorem moved_undo (c : Orientation Location) (a p q : Location) (forward : Bool)
    (opening : Opening c.radius (distanceSq p q)) : moved c (moved c a p q forward) p q (!forward) = a := by
  cases forward with
  | false => simpa [moved,Orientation.radius] using result_inverse opening c.center a (!referenceLeft c.center c.base c.front)
  | true => simpa [moved,Orientation.radius] using result_inverse opening c.center a (referenceLeft c.center c.base c.front)

theorem advance_undo [DecidableEq S] (f : S → Orientation Location) (keys : K → Location)
    (x : S → Location) (r : Round S K) (forward : Bool) (independent : r.independent)
    (opening : Opening (f r.target).radius (distanceSq (x r.driver) (effective f x keys r))) :
    advance f (advance f x keys r forward) keys r (!forward) = x := by
  let next := advance f x keys r forward
  have fixed (i) (ne : i ≠ r.target) : next i = x i := by simp only [next,advance,ite_eq_right ne]
  have key : effective f next keys r = effective f x keys r := by
    cases nonce : r.nonce with
    | none => simp [effective,nonce]
    | some i =>
      have ne := independent.2 i (by simp [nonce])
      simp only [effective,nonce,fixed i ne]
  funext i
  by_cases changed : i = r.target
  · subst i
    change advance f next keys r (!forward) r.target = _
    simp only [advance,ite_true,fixed _ independent.1,key]
    simp only [next,advance,ite_true]
    rw [moved_undo _ _ _ _ _ opening,moved_undo _ _ _ _ _ opening]
  · change advance f next keys r (!forward) i = _
    simp only [advance,ite_eq_right changed,fixed i changed]

private theorem rounds_append [DecidableEq S] (f : S → Orientation Location) (keys : K → Location)
    (sign : Bool) (a b : List (Round S K)) (x : S → Location) :
    roundsValue f keys sign (a ++ b) x = roundsValue f keys sign b (roundsValue f keys sign a x) := by
  induction a generalizing x with
  | nil => rfl
  | cons r rs ih => exact ih _

/-- Reversing a chain with its driver and nonce fixed during each update
recovers every starting component. This applies to both paper round orders. -/
theorem undo_chain [DecidableEq S] (f : S → Orientation Location) (x : S → Location) (keys : K → Location)
    (rs : List (Round S K)) (D : ℝ) (valid : ∀ i, (f i).Valid) (radii : ∀ i, (f i).radius = D)
    (on : ∀ i, distanceSq (x i) (f i).center = D)
    (law : ∀ r ∈ rs, r.independent ∧ distanceSq (keys r.anchor) (f r.driver).center < D)
    (forward : Bool) :
    roundsValue f keys (!forward) rs.reverse (roundsValue f keys forward rs x) = x := by
  induction rs generalizing x with
  | nil => rfl
  | cons r rs ih =>
    obtain ⟨independent,inside⟩ := law r List.mem_cons_self
    have opening := anchor_opening (on r.driver) (effective_inside f x keys r D valid radii on inside)
    have rest := ih (advance f x keys r forward)
      (advance_boundary f x keys r forward D (radii _) on opening)
      (fun t mem => law t (List.mem_cons_of_mem _ mem))
    rw [List.reverse_cons,rounds_append]
    change advance f (roundsValue f keys (!forward) rs.reverse
      (roundsValue f keys forward rs (advance f x keys r forward))) keys r (!forward) = x
    rw [rest]
    exact advance_undo f keys x r forward independent ((radii _).symm ▸ opening)

/-- Maximum allocations and number of signed swings in this finite program. -/
def Program.growth {P} : Program P → ℕ
  | .finish _ => 0
  | .modulate _ _ _ _ rest => 2 + rest.growth
  | .swing _ _ _ _ _ rest => 8 + rest.growth

def Program.swings {P} : Program P → ℕ
  | .finish _ => 0
  | .modulate _ _ _ _ rest => rest.swings
  | .swing _ _ _ _ _ rest => rest.swings + 1

private theorem budget_bound (program : Program P) (n : ℕ) :
    program.budget n ≤ program.swings * (8 * (n + program.growth) + 1) := by
  induction program generalizing n with
  | finish => simp [Program.budget,Program.swings]
  | modulate _ _ _ _ _ ih =>
    simpa only [Program.budget,Program.growth,Program.swings,Nat.add_assoc] using ih (n+2)
  | swing _ _ _ _ _ rest ih =>
    have tail := ih (n+8)
    simp only [Program.budget,Program.growth,Program.swings]
    rw [Nat.add_assoc n 8 rest.growth |>.symm, Nat.succ_mul rest.swings]
    exact (Nat.add_le_add (by omega : 8*(n+8)+1 ≤ 8*(n+8+rest.growth)+1) tail).trans_eq (Nat.add_comm _ _)

private theorem chain_size [DecidableEq S] (rs : List (Round S K)) (f : S → Orientation P)
    (x : S → P) (ks : K → P) (outputs : List S) (forward : Bool) :
    let prog := chain rs f x ks outputs forward
    prog.swings = 2 * rs.length ∧ prog.growth ≤ 18 * rs.length := by
  induction rs generalizing P with
  | nil => simp [chain,Program.swings,Program.growth]
  | cons r rs ih =>
    have tail {Q : Type} (old : P → Q) :=
      ih (fun i => (f i).map (fun p => some (some (old p))))
        (fun i => if i = r.target then none else some (some (old (x i))))
        ((fun p => some (some (old p))) ∘ ks)
    cases nonce : r.nonce with
    | none =>
      have counts := tail id
      simp only [chain,nonce,double,Program.swings,Program.growth,List.length_cons]
      dsimp only at counts
      omega
    | some j =>
      have counts := tail (some (α := P))
      simp only [chain,nonce,double,Program.swings,Program.growth,List.length_cons]
      dsimp only at counts
      omega

/-- Work of the evaluator, starting with all its input creations in the local
drawing. The finite expression is uniform over all keys and boundary states
at this stock size and depth. Both signs use the same bound. -/
theorem run_chain [DecidableEq S] (s : Frame M) (rounds : List (Round S K)) (f : S → Orientation s.Point)
    (state : S → s.Point) (anchors : K → s.Point) (outputs : List S) (forward : Bool) (D : ℝ)
    (valid : ∀ i, ((f i).map s.pos).Valid) (radii : ∀ i, ((f i).map s.pos).radius = D)
    (boundary : ∀ i, distanceSq (s.pos (state i)) (s.pos (f i).center) = D)
    (inside : ∀ r ∈ rounds, distanceSq (s.pos (anchors r.anchor)) (s.pos (f r.driver).center) < D) :
    let N := (heldPoints s.catalog.steps).length
    let m := rounds.length
    ∃ (t : Frame M) (ps : List t.Point) (qs : List DifferenceTest),
      (chain rounds f state anchors outputs forward).run s.ops s.catalog id = some (Output.ofFrame t ps qs) ∧
      ps.map t.pos = outputs.map (roundsValue (fun i => (f i).map s.pos) (s.pos ∘ anchors) forward rounds (s.pos ∘ state)) ∧
      qs.length ≤ 2*m*(8*(N+18*m)+1) := by
  intro N m
  have ⟨allowed,meaning⟩ := chain_semantics rounds (fun i => (f i).map s.pos) (s.pos ∘ anchors) D valid radii inside (s.pos ∘ state) boundary
    f state anchors s.pos (fun _ => rfl) (fun _ => rfl) (fun _ => rfl) outputs forward
  let prog := chain rounds f state anchors outputs forward
  obtain ⟨t,ps,qs,ran,placed,actual⟩ := prog.run_verified s id allowed
  obtain ⟨count,growth⟩ := chain_size rounds f state anchors outputs forward
  have ceiling := budget_bound prog N
  change prog.swings = 2*m at count
  change prog.growth ≤ 18*m at growth
  rw [count] at ceiling
  exact ⟨t,ps,qs,ran,placed.trans meaning, actual.trans (ceiling.trans
    (Nat.mul_le_mul_left _ (Nat.add_le_add_right (Nat.mul_le_mul_left 8 (Nat.add_le_add_left growth N)) 1)))⟩

end RelationalCrypto.CompassProgram
