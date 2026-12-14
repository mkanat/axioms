module
public import ScaleneSpace.Ruler

/-! Construct the first frame and execute arbitrary subsequent requests, retaining
only the points actually created. The same construction works in either orientation. -/

@[expose] public section
namespace ScaleneSpace
open Strip

namespace Ruler
variable (R : Ruler)

/-- All bisections use the same relation on the refined records. -/
theorem midpoint_at (K : Layout Q) (f : R.Point → Q)
    (old : ∀ p, K.address (f p) = refine (R.layout.address p)) {a b : R.Point}
    (ab : a ≠ b) (m : Q) (atMark : K.address m = R.layout.address a ++ R.layout.address b) :
    Midpoint K.stage (f a) m (f b) := by
  have forward {x y : R.Point} (xy : R.layout.chain.before x y)
      (atM : K.address m = R.layout.address x ++ R.layout.address y) :
      Midpoint K.stage (f x) m (f y) := by
    have xm : K.chain.before (f x) m := by
      change read _ _ = .lt
      rw [old,atM]; exact (read_shift ..).trans xy
    have my : K.chain.before m (f y) := by
      change read _ _ = .lt
      rw [old,atM,append_comm (R.layout.address x)]; exact (read_shift ..).trans xy
    refine ⟨K.between_of_before xm my, equal.mpr ?_⟩
    change gap (K.address (f x)) (K.address m) = gap (K.address m) (K.address (f y))
    rw [old,old,atM]
    have ⟨l,r⟩ := midpoint_gaps (R.layout.address x) (R.layout.address y)
    exact l.trans r.symm
  rcases R.layout.chain.total ab with h | h
  · exact forward h atMark
  · exact (forward h (atMark.trans (append_comm ..))).reverse

def bisect (a b : R.Point) (ab : a ≠ b) : { C : Change R // Correct R (.bisect a b ab) C } := by
  let L := R.layout
  let center := L.address a ++ L.address b
  have base : L.refined.address R.left = [] := by
    change refine (R.layout.address R.left) = []; rw [R.origin]; rfl
  have bound (p : R.Point) : read (L.refined.address p) (L.refined.address R.right) ≠ .gt :=
    (read_refine ..).symm ▸ R.bound p
  have transformed (e : Side R.Point) : L.refined.strip e = refine (L.strip e) := gap_refine ..
  cases R.births.lookup L.refined.address center with
  | found p hp =>
    let T : Ruler := ⟨_,R.births,L.refined,R.unit,R.left,R.right,base,bound⟩
    let C : Change R := ⟨T,id,fun h => h,
      L.preserves L.refined id (fun h => h) refine read_refine gap_refine transformed,
      fun x y => ⟨fun h => (read_refine _ _).symm.trans h, fun h => (read_refine _ _).trans h⟩,
      rfl,p,fun q => .inl ⟨q,rfl⟩⟩
    exact ⟨C,rfl,rfl,R.midpoint_at L.refined id (fun _ => rfl) ab p hp⟩
  | absent fresh =>
    let K := L.refined.insert center (fun p => (fresh p).symm)
    have upper : read center (L.refined.address R.right) ≠ .gt := (add_both (R.bound a) (R.bound b)).1
    let T : Ruler := ⟨_,.create R.births,K,R.unit.map some Option.some.inj,some R.left,some R.right,
      base,fun | none => upper | some p => bound p⟩
    let C : Change R := ⟨T,some,Option.some.inj,
      L.preserves K some Option.some.inj refine read_refine gap_refine transformed,
      fun x y => ⟨fun h => (read_refine _ _).symm.trans h, fun h => (read_refine _ _).trans h⟩,
      rfl,none,coverNew⟩
    exact ⟨C,rfl,rfl,R.midpoint_at K some (fun _ => rfl) ab none rfl⟩

def perform (q : Request R) : { C : Change R // Correct R q C } := match q with
  | .left => R.extendLeft
  | .right => R.extendRight
  | .bisect a b h => R.bisect a b h

/-- On a segment already bisected, the returned mark is exactly the old point.
Coverage then implies that no additional point entered the stage. -/
theorem reuses_midpoint {a b m : R.Point} (mid : Midpoint R.stage a m b) :
    let C := (R.bisect a b mid.xz).val
    C.mark = C.old m ∧ ∀ q, ∃ p, C.old p = q := by
  let result := R.bisect a b mid.xz
  let C := result.val
  have made := result.property.2.2
  have same : C.mark = C.old m := C.next.births.midpoint_unique C.next.layout.linearConsistency
    made (C.preserves.midpoint mid)
  refine ⟨same, fun q => ?_⟩
  rcases C.covers q with old | atMark
  · exact old
  · exact ⟨m,(atMark.trans same).symm⟩

end Ruler

namespace FirstFrame

def empty : Layout Empty where
  address p := nomatch p
  injective := fun {p} => nomatch p

def single := empty.insert [] (fun p => nomatch p)
def pair := single.insert [()] (by
  intro p; cases p with
  | none => intro e; have k := congrArg (read [()]) e; separate_outcomes
  | some p => exact nomatch p)
def triple := pair.insert [(),()] (by
  intro p; cases p with
  | none => intro e; have k := congrArg (read [(),()]) e; separate_outcomes
  | some p =>
    cases p with
    | none => intro e; have k := congrArg (read [(),()]) e; separate_outcomes
    | some p => exact nomatch p)

abbrev Point := Created (Created (Created Empty))
def a : Point := some (some none)
def b : Point := some none
def c : Point := none

theorem insertion_preserves (L : Layout P) (r : Record) (fresh : ∀ x, r ≠ L.address x) :
    Placement L.stage (L.insert r fresh).stage :=
  L.preserves _ some Option.some.inj id (fun _ _ => rfl) (fun _ _ => rfl) (fun _ => rfl)

theorem creations : Placement empty.stage single.stage ∧ Placement single.stage pair.stage ∧
    Placement pair.stage triple.stage :=
  ⟨insertion_preserves ..,insertion_preserves ..,insertion_preserves ..⟩

theorem midpoint : Midpoint triple.stage a b c :=
  ⟨triple.between_of_before (x := a) (y := b) (z := c) rfl rfl, rfl⟩

def ruler : Ruler where
  Point := Point
  births := .create (.create (.create .empty))
  layout := triple
  left := a
  right := c
  unit := ⟨a,b,midpoint.xy⟩
  origin := rfl
  bound p := by
    cases p with
    | none => decide
    | some p =>
      cases p with
      | none => decide
      | some p => cases p with
        | none => decide
        | some p => exact nomatch p

end FirstFrame

/-- Reachability starts at the exhibited first midpoint, and remains closed under
every request on the current marks. There is no pre-existing infinite set of points. -/
inductive Constructed : Ruler → Prop where
  | first : Constructed FirstFrame.ruler
  | step (built : Constructed R) (req : Ruler.Request R) :
      Constructed (R.perform req).val.next

theorem ruler_step (built : Constructed R) (q : Ruler.Request R) :
    ∃ C : Ruler.Change R, R.Correct q C ∧ Constructed C.next ∧
      LinearConsistency C.next.stage ∧ Aligned C.next.stage id C.next.layout.chain := by
  let C := (R.perform q).val
  exact ⟨C, (R.perform q).property, .step built q, C.next.layout.linearConsistency,
    fun h k => C.next.layout.between_of_before h k⟩

end ScaleneSpace
