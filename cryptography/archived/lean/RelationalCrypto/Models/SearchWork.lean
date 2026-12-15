import RelationalCrypto.Observer.SearchWork
import RelationalCrypto.Models.PlaneRuler

/-! The received oracle work may vary between calls. The number of separate
local comparisons is the number of halvings plus the final successful test. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.Bisection
open Ruler Intersections

def oracleWork (log : List Event) := log.filterMap fun | .call qs => some qs | .width => none
def localWork (log : List Event) := log.filterMap fun | .width => some DifferenceTest.less | .call _ => none
def inspections (log : List Event) := log.flatMap fun | .call qs => qs | .width => [.less]

theorem cost_split (log : List Event) :
    (inspections log).length = ((oracleWork log).map List.length).sum + (localWork log).length := by
  induction log with
  | nil => rfl
  | cons e es ih => cases e <;> simp [inspections,oracleWork,localWork] at * <;> omega

theorem search_metered (read : Reader M) {start out : Bracket M} {probes}
    (ran : seek read.verdict start = some (out,probes)) :
    ∃ log, recordedSeek read start = some (out,log) ∧
      (oracleWork log).length = probes.length ∧ localWork log = [] := by
  induction h : probes.length using Nat.strong_induction_on generalizing probes start with
  | ind n ih =>
    rw [seek.eq_1] at ran
    rw [recordedSeek.eq_1]
    by_cases left : (read start.grid start.lo).left
    · simp only [Reader.verdict,left,ite_true] at ran ⊢
      cases rest : seek read.verdict start.growLeft with
      | none => simp [rest] at ran
      | some res =>
        obtain ⟨b,ps⟩ := res
        simp [rest] at ran
        obtain ⟨rfl,rfl⟩ := ran
        obtain ⟨log,recorded,count,localQs⟩ := ih ps.length (by simp at h; omega) rest rfl
        subst n
        exact ⟨.call (read start.grid start.lo).work :: log,by simp [recorded],
          by simpa [oracleWork] using count,by simpa [localWork] using localQs⟩
    · by_cases right : (read start.grid start.hi).left
      · simp [Reader.verdict,left,right] at ran
        obtain ⟨rfl,rfl⟩ := ran
        subst n
        exact ⟨[.call (read start.grid start.lo).work,.call (read start.grid start.hi).work],by simp [left,right],rfl,rfl⟩
      · simp [Reader.verdict,left,right] at ran ⊢
        cases rest : seek read.verdict start.growRight with
        | none => simp [rest] at ran
        | some res =>
          obtain ⟨b,ps⟩ := res
          simp [rest] at ran
          obtain ⟨rfl,rfl⟩ := ran
          obtain ⟨log,recorded,count,localQs⟩ := ih ps.length (by simp at h; omega) rest rfl
          subst n
          exact ⟨.call (read start.grid start.lo).work :: .call (read start.grid start.hi).work :: log,
            by simp [recorded],by simpa [oracleWork] using count,by simpa [localWork] using localQs⟩

theorem bisect_metered (read : Reader M) (small : Bracket M → Bool) {start out : Bracket M} {halves}
    (ran : bisectUntil read.verdict small start = some (out,halves)) :
    ∃ log, recordedBisect read small start = some (out,log) ∧
      (oracleWork log).length = halves.length ∧ (localWork log).length = halves.length + 1 := by
  induction h : halves.length using Nat.strong_induction_on generalizing halves start with
  | ind n ih =>
    rw [bisectUntil.eq_1] at ran
    rw [recordedBisect.eq_1]
    by_cases stop : small start
    · simp [stop] at ran
      obtain ⟨rfl,rfl⟩ := ran
      subst n
      exact ⟨[.width],by simp [stop],rfl,rfl⟩
    · simp only [ite_eq_right stop] at ran ⊢
      cases rest : bisectUntil read.verdict small (start.narrow read.verdict) with
      | none => simp [rest] at ran
      | some res =>
        obtain ⟨b,hs⟩ := res
        simp [rest] at ran
        obtain ⟨rfl,rfl⟩ := ran
        obtain ⟨log,recorded,calls,widths⟩ := ih hs.length (by simp at h; omega) rest rfl
        change (recordedBisect read small (start.chooseHalf _ _)) = some _ at recorded
        dsimp only [Reader.verdict] at recorded
        subst n
        let mid := start.grid.midpoint start.lo start.hi
        refine ⟨.width :: .call (read mid.grid mid.point).work :: log,by simp [recorded,mid],?_,?_⟩
        · simpa [oracleWork] using calls
        · simpa [localWork] using widths

/-- The terminating and continuing width tests ask exactly the same type of
strict question, using creations in the drawing after placing the ruler. -/
theorem width_question (s : Frame M) (o u a b : s.Point) (br : Bracket N) :
    let placed := placeRuler s.ops s.catalog o u br.grid
    let C := comparison s.interp placed.stage (placeRuler_spec s o u br.grid).1
    let q := (DifferenceTest.less,(placed.ruler br.lo,placed.ruler br.hi),(placed.old a,placed.old b))
    (InspectionTree.inspect q InspectionTree.verdict).run (DifferenceTest.answer C) =
      (planeSmall s.ops s.catalog o u a b br,[q]) := by
  dsimp only [InspectionTree.run,DifferenceTest.answer,planeSmall]
  simp [Intersections.comparison]
  exact Bool.eq_iff_iff.mpr decide_eq_true_iff

/-- A record-based reading of each presented reply uses the directed output
frame. The traced local width question is the one charged Axiom 4 inspection. -/
theorem search_work (s : Frame M) (o u a b : s.Point)
    (oracle : (stage : Catalog M (Pair s.Coeff)) → stage.Point → PlaneReading M × List DifferenceTest)
    {start br out : Bracket N} {probes halves}
    (seekDone : seek (askPlane s.ops s.catalog o u (fun g p => (oracle g p).1)) start = some (br,probes))
    (bisectDone : bisectUntil (askPlane s.ops s.catalog o u (fun g p => (oracle g p).1))
      (planeSmall s.ops s.catalog o u a b) br = some (out,halves)) :
    let read := planeReader (N := N) s.ops s.catalog o u oracle
    ∃ before after, recordedSeek read start = some (br,before) ∧
      recordedBisect read (planeSmall s.ops s.catalog o u a b) br = some (out,after) ∧
      (oracleWork (before ++ after)).length = probes.length + halves.length ∧
      (inspections (before ++ after)).length =
        ((oracleWork (before ++ after)).map List.length).sum + halves.length + 1 := by
  intro read
  obtain ⟨before,found,probed,none⟩ := search_metered read seekDone
  obtain ⟨after,narrowed,asked,widths⟩ := bisect_metered read _ bisectDone
  refine ⟨before,after,found,narrowed,?_,?_⟩
  · simpa only [oracleWork,List.filterMap_append,List.length_append] using congrArg₂ (· + ·) probed asked
  · have localCount : (localWork (before ++ after)).length = halves.length + 1 := by
      change ((before ++ after).filterMap _).length = _
      rw [List.filterMap_append]
      change (localWork before ++ localWork after).length = _
      rw [none,List.nil_append,widths]
    rw [cost_split,localCount,Nat.add_assoc]

/-- The localization and work statements concern the same executed search,
including the zero-halving branch and variable-cost oracle evaluations. -/
theorem metered_localization (s : Frame M) {o u a b : s.Point} (unit : o ≠ u) (tolerance : a ≠ b)
    (oracle : (stage : Catalog M (Pair s.Coeff)) → stage.Point → PlaneReading M × List DifferenceTest)
    {T : lineParameters s o u → ℝ} (inj : Function.Injective T)
    (preserves : ∀ i j k, k ∈ Set.uIcc i j → T k ∈ Set.uIcc (T i) (T j))
    {first second : lineParameters s o u} (orientation : first < second) (images : T first < T second)
    (x : lineParameters s o u)
    (outputs : ∀ (g : Grid N) p, let out := placeRuler s.ops s.catalog o u g
      Nonempty ((oracle out.stage (out.ruler p)).1.Outputs (T ⟨g.value p,grid_on_constructible_line s o u g p⟩) (T x)))
    (start : Bracket N) (valid : start.grid.Valid) (ordered : start.coords.1 < start.coords.2) :
    let read := planeReader (N := N) s.ops s.catalog o u oracle
    let small := planeSmall s.ops s.catalog o u a b
    let size := frameDistance s a b / frameDistance s o u
    ∃ br out before after, recordedSeek read start = some (br,before) ∧
      recordedBisect read small br = some (out,after) ∧
      (out.coords.1 : ℝ) ≤ x.val ∧ x.val ≤ (out.coords.2 : ℝ) ∧ small out = true ∧
      (inspections (before ++ after)).length =
        ((oracleWork (before ++ after)).map List.length).sum + (oracleWork after).length + 1 ∧
      ∀ k : ℕ, ((|br.coords.1 - br.coords.2| : ℚ) : ℝ) / 2^k < size → (oracleWork after).length ≤ k := by
  intro read small size
  obtain ⟨br,probes,out,halves,seekDone,done,lo,hi,stop,limit⟩ := search_constructible_line s unit tolerance
    (fun stage p => (oracle stage p).1) inj preserves orientation images x outputs start valid ordered
  obtain ⟨before,after,seek',run',_,cost⟩ := search_work s o u a b oracle seekDone done
  obtain ⟨after',matchRun,num,_⟩ := bisect_metered read small done
  have same : after = after' := (Prod.mk.inj (Option.some.inj (run'.symm.trans matchRun))).2
  subst after'
  exact ⟨br,out,before,after,seek',run',lo,hi,stop,num ▸ cost,fun k enough => num ▸ limit k enough⟩

end RelationalCrypto.Bisection
