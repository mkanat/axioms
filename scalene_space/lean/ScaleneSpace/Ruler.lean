module
public import ScaleneSpace.Model

/-! §14.3. Search only the actual creation history. Refinement replaces each
unit-step record by two copies; it changes neither old judgments nor the point
domain. The requested mark is then reused or created. -/

@[expose] public section
namespace ScaleneSpace
open Strip

theorem Births.midpoint_unique (history : Births P) {S : Stage P} (linear : LinearConsistency S)
    {a b c d : P} (m : Midpoint S a b c) (n : Midpoint S a d c) : b = d := by
  letI := history.pointEquality
  exact ScaleneSpace.midpoint_unique linear m n

inductive Lookup (address : P → Record) (target : Record) where
  | found (p : P) (atTarget : address p = target)
  | absent (fresh : ∀ p, address p ≠ target)

def Births.lookup : (s : Births P) → (address : P → Record) → (r : Record) → Lookup address r
  | .empty, _, _ => .absent (fun p => nomatch p)
  | .create old, address, r =>
    if h : read (address none) r = .eq then .found none (equal.mp h)
    else match old.lookup (fun p => address (some p)) r with
      | .found p hp => .found (some p) hp
      | .absent fresh => .absent fun
        | none => fun eq => h (equal.mpr eq)
        | some p => fresh p

/-- A creation adds precisely one named mark; all other addresses are supplied by the old layout. -/
def Layout.insert (L : Layout P) (r : Record) (fresh : ∀ x, r ≠ L.address x) :
    Layout (Created P) where
  address
    | none => r
    | some p => L.address p
  injective := by
    intro p q h
    cases p <;> cases q
    · rfl
    · exact (fresh _ h).elim
    · exact (fresh _ h.symm).elim
    · exact congrArg some (L.injective h)

def Layout.shift (L : Layout P) (s : Record) : Layout P where
  address x := s ++ L.address x
  injective h := L.injective (equal.mp ((read_shift ..).symm.trans (equal.mpr h)))

def Layout.refined (L : Layout P) : Layout P where
  address x := refine (L.address x)
  injective h := L.injective (equal.mp ((read_refine ..).symm.trans (equal.mpr h)))

structure Ruler where
  Point : Type
  births : Births Point
  layout : Layout Point
  unit : Side Point
  left : Point
  right : Point
  origin : layout.address left = []
  bound : ∀ p, read (layout.address p) (layout.address right) ≠ .gt

namespace Ruler
variable (R : Ruler)

abbrev stage := R.layout.stage

theorem after_left {p} (ne : R.left ≠ p) : R.layout.chain.before R.left p := by
  change read _ _ = .lt
  rw [R.origin]
  cases h : R.layout.address p with
  | nil => exact (ne (R.layout.injective (R.origin.trans h.symm))).elim
  | cons => rfl

theorem before_right {p} (ne : p ≠ R.right) : R.layout.chain.before p R.right := by
  cases h : read (R.layout.address p) (R.layout.address R.right) with
  | lt => exact h
  | eq => exact (ne (R.layout.injective (equal.mp h))).elim
  | gt => exact (R.bound p h).elim

inductive Request (R : Ruler) where
  | left | right
  | bisect (a b : R.Point) (different : a ≠ b)

/-- The result of a request records the actual old-point embedding, including
all old gap ranks, and accounts for every point of the resulting stage. -/
structure Change (R : Ruler) where
  next : Ruler
  old : R.Point → next.Point
  injective : ∀ {p q}, old p = old q → p = q
  preserves : Preservation R.stage next.stage old injective
  orientation : ∀ x y, next.layout.chain.before (old x) (old y) ↔ R.layout.chain.before x y
  sameUnit : next.unit = R.unit.map old injective
  mark : next.Point
  covers : ∀ q, (∃ p, old p = q) ∨ q = mark

def Change.atUnit {R : Ruler} (C : Change R) (x y : C.next.Point) : Prop :=
  ∃ ne : x ≠ y, C.next.stage.read ⟨x,y,ne⟩ C.next.unit = .eq

def Correct (req : Request R) (C : Change R) : Prop := match req with
  | .left => C.next.left = C.mark ∧ C.next.right = C.old R.right ∧
      C.atUnit C.mark (C.old R.left) ∧
      ∀ p, R.left ≠ p → Between C.next.stage C.mark (C.old R.left) (C.old p)
  | .right => C.next.right = C.mark ∧ C.next.left = C.old R.left ∧
      C.atUnit (C.old R.right) C.mark ∧
      ∀ p, p ≠ R.right → Between C.next.stage (C.old p) (C.old R.right) C.mark
  | .bisect a b _ => C.next.left = C.old R.left ∧ C.next.right = C.old R.right ∧
      Midpoint C.next.stage (C.old a) C.mark (C.old b)

theorem coverNew (q : Option P) : (∃ p, some p = q) ∨ q = none := by
  cases q with
  | none => exact .inr rfl
  | some p => exact .inl ⟨p,rfl⟩

def extendRight : { C : Change R // Correct R .right C } := by
  let L := R.layout
  let u := L.strip R.unit
  let endAt := L.address R.right ++ u
  have beyond : ∀ p, read (L.address p) endAt = .lt := by
    intro p
    have right : read (L.address R.right) endAt = .lt :=
      (read_append ..).trans (L.positive R.unit)
    cases h : read (L.address p) (L.address R.right) with
    | lt => exact Strip.strictTrans h right
    | eq => exact (equal.mp h) ▸ right
    | gt => exact (R.bound p h).elim
  let K := L.insert endAt (fun x => (ne_of_lt (beyond x)).symm)
  let T : Ruler := ⟨_, .create R.births, K, R.unit.map some Option.some.inj,
    some R.left, none, R.origin, fun
      | none => by change read endAt endAt ≠ .gt; rw [diag]; decide
      | some p => not_gt_of_lt (beyond p)⟩
  let C : Change R := ⟨T,some,Option.some.inj,
    L.preserves K some Option.some.inj id (fun _ _ => rfl) (fun _ _ => rfl) (fun _ => rfl),
    fun _ _ => Iff.rfl,rfl,none,coverNew⟩
  refine ⟨C,rfl,rfl,⟨old_ne_fresh _,equal.mpr (gap_append ..)⟩,?_⟩
  exact fun p ne => K.between_of_before (R.before_right ne) (beyond R.right)

def extendLeft : { C : Change R // Correct R .left C } := by
  let L := R.layout
  let u := L.strip R.unit
  have beyond (x : R.Point) : read [] (u ++ L.address x) = .lt := by
    cases h : u with
    | nil => have k := L.positive R.unit; change read [] u = .lt at k; rw [h] at k; separate_outcomes
    | cons => rfl
  let K := (L.shift u).insert [] (fun x => ne_of_lt (beyond x))
  have side (e : Side R.Point) : K.strip (e.map some Option.some.inj) = L.strip e :=
    gap_shift u _ _
  let T : Ruler := ⟨_, .create R.births, K, R.unit.map some Option.some.inj,
    none, some R.right, rfl, fun
      | none => not_gt_of_lt (beyond R.right)
      | some p => (read_shift u _ _).symm ▸ R.bound p⟩
  let C : Change R := ⟨T,some,Option.some.inj,
    L.preserves K some Option.some.inj id (fun _ _ => rfl) (fun _ _ => rfl) side,
    fun x y => ⟨fun h => (read_shift u _ _).symm.trans h, fun h => (read_shift u _ _).trans h⟩,
    rfl,none,coverNew⟩
  refine ⟨C,rfl,rfl,⟨(old_ne_fresh _).symm, equal.mpr ?_⟩,?_⟩
  · change gap [] (u ++ L.address R.left) = K.strip (R.unit.map some Option.some.inj)
    rw [side, show L.address R.left = [] from R.origin,Strip.append_end]; rfl
  · intro p ne
    exact K.between_of_before (beyond R.left) ((read_shift u _ _).trans (R.after_left ne))

end Ruler
end ScaleneSpace
