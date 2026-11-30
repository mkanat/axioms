import RelationalCrypto.Observer.CompassProgram
import RelationalCrypto.Models.ScheduledWork

/-! Correct positions and inspection bounds under sequential composition.
The model interprets the local record operations and the returned identities. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.CompassProgram
open Intersections QuadraticTower EvaluationCost ChordSwing Scheduled

abbrev Location := Pair ℝ

noncomputable def moved (c : Orientation Location) (y p q : Location) (forward : Bool) :=
  let left := referenceLeft c.center c.base c.front
  result c.center y (distanceSq c.base c.center) (distanceSq p q) (if forward then left else !left)

noncomputable def adjusted (src dst key z : Location) :=
  directedPoint key (along z (diff dst src) 1) (1/2)

def Orientation.Valid (c : Orientation Location) := QuarterReference c.center c.base c.front c.back

def extend (pos : P → Location) (w : Location) (p : Option P) := p.elim w pos

/-- Each intermediate result interprets the new identity in the next instruction. -/
noncomputable def Program.values {P} (program : Program P) (pos : P → Location) : List Location :=
  match program with
  | .finish xs => xs.map pos
  | .swing c y p q sign rest => rest.values (extend pos (moved (c.map pos) (pos y) (pos p) (pos q) sign))
  | .modulate src dst k z rest => rest.values (extend pos (adjusted (pos src) (pos dst) (pos k) (pos z)))

def Program.Valid {P} (program : Program P) (pos : P → Location) : Prop :=
  match program with
  | .finish _ => True
  | .swing c y p q sign rest =>
    let frame := c.map pos
    let radius := distanceSq frame.base frame.center
    frame.Valid ∧ distanceSq (pos y) frame.center = radius ∧ Opening radius (distanceSq (pos p) (pos q)) ∧
      rest.Valid (extend pos (moved frame (pos y) (pos p) (pos q) sign))
  | .modulate src dst k z rest => rest.Valid (extend pos (adjusted (pos src) (pos dst) (pos k) (pos z)))

/-- The work proof can count the current creations. The observer passes
the actual drawing to the next instruction. -/
def Program.budget {P} (program : Program P) (stock : ℕ) : ℕ :=
  match program with
  | .finish _ => 0
  | .modulate _ _ _ _ rest => rest.budget (stock + 2)
  | .swing _ _ _ _ _ rest => 8 * (stock + 8) + 1 + rest.budget (stock + 8)

theorem Program.budget_mono (program : Program P) : Monotone program.budget := by
  induction program with
  | finish => intro _ _ _; rfl
  | modulate _ _ _ _ _ ih => exact fun _ _ le => ih (Nat.add_le_add_right le 2)
  | swing _ _ _ _ _ _ ih =>
    intro a b le
    have larger := Nat.add_le_add_right le 8
    exact Nat.add_le_add (Nat.add_le_add_right (Nat.mul_le_mul_left 8 larger) 1) (ih larger)

theorem inspect_eq (s : Frame M) :
    inspect s.ops s.catalog = DifferenceTest.answer (comparison s.interp s.catalog s.unique) := by
  funext ⟨kind,p,q⟩
  apply Bool.eq_iff_iff.mpr
  cases kind with
  | less => exact (decide_eq_true_iff).symm
  | equal =>
    let C := comparison s.interp s.catalog s.unique
    change equal s.ops s.catalog p q = true ↔ @decide _ (C.decidableCongruent p q) = true
    rw [@decide_eq_true_iff _ (C.decidableCongruent p q),equal_iff s.interp]
    change _ ↔ ¬ (less s.ops s.catalog p q = true) ∧ ¬ (less s.ops s.catalog q p = true)
    rw [less_iff s.interp,less_iff s.interp]
    exact le_antisymm_iff.trans (by simp [not_lt,and_comm])

private theorem adjust_spec (s : Frame M) (src dst key z : s.Point) :
    let out := adjust s.ops s.catalog src dst key z
    let pos := coords s.interp ∘ out.stage.address
    Function.Injective pos ∧ (∀ x, pos (out.old x) = s.pos x) ∧
      pos out.point = adjusted (s.pos src) (s.pos dst) (s.pos key) (s.pos z) ∧
      out.stage.steps.length ≤ s.catalog.steps.length + 2 := by
  let w := Translation.place s.ops s.catalog src dst z
  let record := atParameter s.ops (w.stage.address (w.old key))
    (delta s.ops (w.stage.address w.point) (w.stage.address (w.old key)))
    (s.ops.inv (s.ops.add s.ops.one s.ops.one))
  let m := w.stage.insert (same s.ops) record
  have closed : Closed (Set.univ : Set Location) := fun _ _ _ _ _ _ _ _ => trivial
  obtain ⟨unique,old,here⟩ := Translation.place_spec closed s (Set.subset_univ _) src dst z
  obtain ⟨distinct,sameOld,mid⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp)
    w.stage record unique
  refine ⟨distinct,fun x => (sameOld _).trans (old x),mid.trans ?_,?_⟩
  · have atKey : coords s.interp (w.stage.address (w.old key)) = s.pos key := old key
    have atW : coords s.interp (w.stage.address w.point) = along (s.pos z) (diff (s.pos dst) (s.pos src)) 1 := here
    norm_num [record,atKey,atW,s.interp.inv,s.interp.add,s.interp.one,adjusted,directedPoint]
  · have a : w.stage.steps.length ≤ s.catalog.steps.length + 1 := Scheduled.insert_size s.catalog _ _
    have b : m.stage.steps.length ≤ w.stage.steps.length + 1 := Scheduled.insert_size w.stage _ _
    change m.stage.steps.length ≤ s.catalog.steps.length + 2
    omega

def Output.ofFrame (t : Frame M) (ps : List t.Point) (qs : List DifferenceTest) : Output M :=
  ⟨_,t.ops,t.catalog,ps,qs⟩

theorem Program.run_verified (program : Program P) (s : Frame M) (held : P → s.Point)
    (valid : program.Valid (s.pos ∘ held)) :
    ∃ (t : Frame M) (ps : List t.Point) (qs : List DifferenceTest),
      program.run s.ops s.catalog held = some (Output.ofFrame t ps qs) ∧
      ps.map t.pos = program.values (s.pos ∘ held) ∧ qs.length ≤ program.budget (heldPoints s.catalog.steps).length := by
  induction program generalizing s with
  | finish xs => exact ⟨s,xs.map held,[],rfl,List.map_map,rfl.le⟩
  | modulate src dst key z rest ih =>
    let m := adjust s.ops s.catalog (held src) (held dst) (held key) (held z)
    obtain ⟨unique,old,point,size⟩ := adjust_spec s (held src) (held dst) (held key) (held z)
    let u : Frame M := ⟨_,s.ops,s.interp,m.stage,unique⟩
    let next v := Option.elim v m.point (m.old ∘ held)
    have pos : u.pos ∘ next = extend (s.pos ∘ held) (adjusted (s.pos (held src)) (s.pos (held dst))
        (s.pos (held key)) (s.pos (held z))) := by
      funext v; cases v with | none => exact point | some p => exact old _
    obtain ⟨t,ps,qs,done,values,cost⟩ := ih u next (by rw [pos]; exact valid)
    refine ⟨t,ps,qs,done,?_,cost.trans (rest.budget_mono ?_)⟩
    · rw [pos] at values; exact values
    · rw [held_size,held_size]; change m.stage.steps.length + 1 ≤ s.catalog.steps.length + 1 + 2
      change m.stage.steps.length ≤ _ at size
      omega
  | swing c y p q forward rest ih =>
    let o := held c.center
    let b := held c.base
    let f := held c.front
    let back := held c.back
    obtain ⟨ref,circle,opening,later⟩ := valid
    obtain ⟨u,g,a,d,made,_,old,available⟩ := prepareStock_correct s o b f back (held y) (held p) (held q) ref circle opening
    let scene := Stock.ofFrame u g a d
    let plan := schedule (g o) (g b) (g f) (g back) (g (held y)) (g (held p)) (g (held q)) forward
    let stock := heldPoints u.catalog.steps
    let C := comparison u.interp u.catalog u.unique
    let report := plan.run C stock
    have checked := verifies_stock s u g o b f back (held y) (held p) (held q) ref circle opening old available
    obtain ⟨point,count,work,_⟩ := checked.2.2 forward
    change report.point.map u.pos = some (moved (c.map (s.pos ∘ held)) (s.pos (held y)) (s.pos (held p)) (s.pos (held q)) forward) at point
    obtain ⟨w,hit,atResult⟩ := Option.map_eq_some_iff.mp point
    let next v := Option.elim v w (g ∘ held)
    have pos : u.pos ∘ next = extend (s.pos ∘ held) (moved (c.map (s.pos ∘ held))
        (s.pos (held y)) (s.pos (held p)) (s.pos (held q)) forward) := by
      funext v; cases v with | none => exact atResult | some p => exact old _
    obtain ⟨t,ps,qs,done,values,cost⟩ := ih u next (by rw [pos]; exact later)
    refine ⟨t,ps,report.questions.map Prod.fst ++ qs,?_,?_,?_⟩
    · unfold Program.run
      dsimp only [o,b,f,back] at made
      rw [made]
      dsimp only [bind,Option.bind,Stock.ofFrame]
      rw [inspect_eq u]
      dsimp only [report,plan,Plan.run,C,stock,o,b,f,back] at hit
      simp only [Function.comp_apply,hit]
      dsimp only [next] at done
      rw [done]; rfl
    · rw [pos] at values; exact values
    · have size := prepareStock_size _ _ _ _ _ _ _ _ _ made
      have grew : stock.length ≤ (heldPoints s.catalog.steps).length + 8 := by
        change (heldPoints u.catalog.steps).length ≤ _
        rw [held_size,held_size]; change u.catalog.steps.length ≤ s.catalog.steps.length + 8 at size
        omega
      change report.scans.length = _ at count
      have passes : report.scans.length ≤ 4 := by rw [count]; split <;> (try split) <;> decide
      have scanWork := (scan_bounds C stock report.scans).2
      have bound := (Nat.mul_le_mul_right (2 * stock.length) passes).trans
        (Nat.mul_le_mul_left 4 (Nat.mul_le_mul_left 2 grew))
      have localWork : report.questions.length ≤ 8*((heldPoints s.catalog.steps).length + 8) + 1 := by
        refine work.trans_le (Nat.add_le_add_right ((scanWork.trans bound).trans_eq ?_) 1)
        ring
      simpa only [List.length_append,List.length_map,Program.budget] using
        Nat.add_le_add localWork (cost.trans (rest.budget_mono grew))

end RelationalCrypto.CompassProgram
