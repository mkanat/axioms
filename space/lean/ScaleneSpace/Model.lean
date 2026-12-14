module
public import ScaleneSpace.Frame
public import ScaleneSpace.Strips

/-! A consistent family of choices for the ruler. Each strip is attached to
an actual point. Auxiliary strip records are never quantified over as points. -/

@[expose] public section
namespace ScaleneSpace
open Strip

namespace Strip

theorem total (a b : Record) : read a b ≠ .gt ∨ read b a ≠ .gt := by
  cases h : read a b with
  | eq | lt => exact .inl (by decide)
  | gt => right; rw [flip a b,h]; decide

theorem triangle_bound (x y z : Record) :
    read (gap x z) (gap x y ++ gap y z) ≠ .gt := by
  have inside {a b c : Record} (ab : read a b ≠ .gt) (bc : read b c ≠ .gt) :
      gap a c = gap a b ++ gap b c := (split ab bc).symm
  have smaller {r s t : Record} (h : s = r ++ t) : read r (s ++ t) ≠ .gt := by
    rw [h,Strip.assoc]; exact le_append _ _
  rcases total x y with xy | yx <;> rcases total y z with yz | zy
  · rw [inside xy yz, diag]; decide
  · rcases total x z with xz | zx
    · apply smaller; rw [gap_comm y z]; exact inside xz zy
    · rw [append_comm]; apply smaller; rw [gap_comm x z, gap_comm y z]
      exact inside zx xy
  · rcases total x z with xz | zx
    · rw [append_comm]; apply smaller; rw [gap_comm x y, append_comm]; exact inside yx xz
    · apply smaller; rw [gap_comm x y, gap_comm x z, append_comm]; exact inside yz zx
  · rw [gap_comm x z, gap_comm x y, gap_comm y z, append_comm, inside zy yx, diag]; decide

end Strip

/-- A consistency witness may assign a strip to each existing side. The axiomatic
Stage has no strip or magnitude field. -/
structure SideRecords (P : Type u) where
  strip : Side P → Record
  reverse : ∀ e, strip e = strip e.reverse
  positive : ∀ e, read [] (strip e) = .lt
  bound : ∀ x y z xy xz yz, read (strip ⟨x,z,xz⟩) (strip ⟨x,y,xy⟩ ++ strip ⟨y,z,yz⟩) ≠ .gt

namespace SideRecords
variable (L : SideRecords P)

def sides : Sides P where
  toTable := table.pullback L.strip
  symmetric e := equal.mpr (L.reverse e)

def value : Item L.sides → Record
  | .side e => L.strip e
  | .gap g => gap (L.strip g.low) (L.strip g.high)

def stage : Stage P where
  toSides := L.sides
  ranks := table.pullback L.value
  sideRank _ _ := rfl
  substitute g k h l := by
    apply equal.mpr
    change gap (L.strip g.low) (L.strip g.high) = gap (L.strip k.low) (L.strip k.high)
    rw [equal.mp h, equal.mp l]
  smaller g := gap_smaller (L.positive g.low) g.ordered
  complement _ _ _ eh fh := Strip.complement eh fh
  nested s := Strip.nested s.left_lt s.right_lt
  combined s t sw := by
    have hs := split (not_gt_of_lt s.left_lt) (not_gt_of_lt s.right_lt)
    have ht := split (not_gt_of_lt t.left_lt) (not_gt_of_lt t.right_lt)
    cases sw <;> intro h k <;>
      change read (gap (L.strip s.low) (L.strip s.high)) (gap (L.strip t.low) (L.strip t.high)) ≠ .gt ∧
        (read (gap (L.strip s.low) (L.strip s.high)) (gap (L.strip t.low) (L.strip t.high)) = .eq ↔ _)
    · rw [← hs, ← ht]; exact add_both h k
    · rw [← hs, ← ht, append_comm (gap (L.strip t.low) _)]; exact add_both h k
  triangle x y z xy xz yz h := by
    let a := L.strip ⟨x,y,xy⟩
    let b := L.strip ⟨x,z,xz⟩
    let c := L.strip ⟨y,z,yz⟩
    change read (gap a b) c ≠ .gt
    have ab : read a b = .lt := h
    rw [← read_shift a (gap a b) c, fill (not_gt_of_lt ab)]
    exact L.bound x y z xy xz yz

end SideRecords

structure Layout (P : Type u) where
  address : P → Record
  injective : ∀ {x y}, address x = address y → x = y

namespace Layout
variable (L : Layout P)

def strip (e : Side P) := gap (L.address e.first) (L.address e.second)

theorem positive (e : Side P) : read [] (L.strip e) = .lt :=
  nonempty_gap fun h => e.distinct (L.injective h)

def records : SideRecords P where
  strip := L.strip
  positive := L.positive
  reverse e := gap_comm (L.address e.first) (L.address e.second)
  bound x y z _ _ _ := triangle_bound (L.address x) (L.address y) (L.address z)

abbrev stage := L.records.stage

def chain : Chain P where
  before x y := read (L.address x) (L.address y) = .lt
  irrefl x := by rw [diag]; decide
  trans := Strip.strictTrans
  total {x y} ne := by
    cases h : read (L.address x) (L.address y) with
    | lt => exact .inl rfl
    | eq => exact (ne (L.injective (equal.mp h))).elim
    | gt => right; rw [Strip.flip _ _,h]; rfl

theorem between_of_before {x y z : P} (xy : L.chain.before x y) (yz : L.chain.before y z) :
    Between L.stage x y z := by
  have ne {a b : P} (h : L.chain.before a b) : a ≠ b := by
    rintro rfl; exact L.chain.irrefl _ h
  let ab : Side P := ⟨x,y,ne xy⟩
  let bc : Side P := ⟨y,z,ne yz⟩
  let ac : Side P := ⟨x,z,ne (L.chain.trans xy yz)⟩
  have sum : L.strip ab ++ L.strip bc = L.strip ac :=
    split (not_gt_of_lt xy) (not_gt_of_lt yz)
  have h : read (L.strip ab) (L.strip ac) = .lt := by
    rw [← sum, read_append]; exact L.positive bc
  refine ⟨ab.distinct, ac.distinct, bc.distinct, h, equal.mpr ?_⟩
  change gap (L.strip ab) (L.strip ac) = L.strip bc
  rw [← sum, gap_append]

theorem line : Line L.stage (fun _ => True) := by
  intro x y z _ _ _ xy xz yz
  rcases L.chain.total xy with xy | yx <;> rcases L.chain.total yz with yz | zy
  · exact .inl (L.between_of_before xy yz)
  · rcases L.chain.total xz with xz | zx
    · exact .inr (.inl (L.between_of_before xz zy).reverse)
    · exact .inr (.inr (L.between_of_before zx xy))
  · rcases L.chain.total xz with xz | zx
    · exact .inr (.inr (L.between_of_before yx xz).reverse)
    · exact .inr (.inl (L.between_of_before yz zx))
  · exact .inl (L.between_of_before zy yx).reverse

theorem linearConsistency : LinearConsistency L.stage := by
  intro p inj _ _
  exact ⟨{ before := fun i j => L.chain.before (p i) (p j)
           irrefl := fun i => L.chain.irrefl (p i)
           trans := L.chain.trans
           total := fun h => L.chain.total (fun e => h (inj e)) },
    fun h k => L.between_of_before h k⟩

theorem nonCoincidence : NonCoincidence (fun x y => L.address x = L.address y) :=
  fun _ _ => L.injective

/-- All old gap ranks, including those never tied with a side, survive a change of records. -/
theorem preserves (K : Layout Q) (f : P → Q) (inj : ∀ {x y}, f x = f y → x = y)
    (transform : Record → Record)
    (outcome : ∀ a b, read (transform a) (transform b) = read a b)
    (cancel : ∀ a b, gap (transform a) (transform b) = transform (gap a b))
    (side : ∀ e, K.strip (e.map f inj) = transform (L.strip e)) :
    Preservation L.stage K.stage f inj := by
  have old e k : K.stage.read (e.map f inj) (k.map f inj) = L.stage.read e k := by
    change read (K.strip _) (K.strip _) = _
    rw [side,side,outcome]; rfl
  refine ⟨old, ?_⟩
  dsimp only
  intro i j
  cases i <;> cases j <;> change read _ _ = read _ _ <;>
    dsimp only [SideRecords.value, records] <;> repeat rw [side]
  all_goals repeat rw [cancel]
  all_goals exact outcome _ _

end Layout
end ScaleneSpace
