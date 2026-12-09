module
public import ScaleneSpace.Construction

/-! Witness the strict branch of the first gap decision as well as the tied
branch used for the ruler. Both branches make exactly the same side comparisons. -/

@[expose] public section
namespace ScaleneSpace.FirstFrame
open Strip

/-- Add the same unit step to each of the three side records, leaving their
relative order fixed and their pairwise gaps unchanged. -/
def strictRecords : SideRecords Point where
  strip e := () :: triple.strip e
  positive _ := rfl
  reverse e := congrArg (List.cons ()) (triple.records.reverse e)
  bound x y z xy xz yz := by
    have old := triple.records.bound x y z xy xz yz
    let l := triple.strip ⟨x,y,xy⟩
    let r := triple.strip ⟨y,z,yz⟩
    change read (triple.strip ⟨x,z,xz⟩) (l ++ (() :: r)) ≠ .gt
    rw [append_step]
    apply le_trans old
    exact not_gt_of_lt (below_next _)

theorem same_side_decisions (e f : Side Point) :
    strictRecords.stage.read e f = triple.stage.read e f := rfl

theorem strict_gaps {x y z : Point} (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z)
    (h : strictRecords.stage.read ⟨x,y,xy⟩ ⟨x,z,xz⟩ = .lt) :
    strictRecords.stage.ranks.read (.gap ⟨_,_,h⟩) (.side ⟨y,z,yz⟩) = .lt := by
  let p := gap (triple.strip ⟨x,y,xy⟩) (triple.strip ⟨x,z,xz⟩)
  let q := triple.strip ⟨y,z,yz⟩
  have le : read p q ≠ .gt := triple.stage.triangle x y z xy xz yz h
  have more := below_next q
  change read p (() :: q) = .lt
  cases cmp : read p q with
  | lt => exact Strip.strictTrans cmp more
  | eq => exact equal.mp cmp ▸ more
  | gt => exact (le cmp).elim

theorem strict_option_linear : LinearConsistency strictRecords.stage := by
  have off {x y z} (h : Between strictRecords.stage x y z) : False := by
    have less := strict_gaps h.xy h.xz h.yz h.shorter
    have eq := h.fills
    rw [less] at eq; separate_outcomes
  intro p _ straight _
  rcases straight with h | h | h <;> exact (off h).elim

/-- The strict option is available after the very same first two creations. -/
theorem strict_placement : Placement pair.stage strictRecords.stage := by
  have endpoints (p : Created (Created Empty)) : p = some none ∨ p = none := by
    cases p with
    | none => exact .inr rfl
    | some old => cases old with
      | none => exact .inl rfl
      | some e => exact nomatch e
  have lone (e : Side (Created (Created Empty))) : pair.strip e = [()] := by
    obtain ⟨x,y,ne⟩ := e
    rcases endpoints x with rfl | rfl <;> rcases endpoints y with rfl | rfl <;>
      first | rfl | exact (ne rfl).elim
  have noGap (g : Gap pair.stage.toSides) : False := by
    have h := g.ordered
    change read (pair.strip _) (pair.strip _) = .lt at h
    rw [lone,lone] at h; separate_outcomes
  have old e f := (same_side_decisions (e.map some Option.some.inj) (f.map some Option.some.inj)).trans
    (creations.2.2.sides e f)
  refine ⟨old,?_⟩
  dsimp only
  intro i j
  cases i with
  | gap g => exact (noGap g).elim
  | side e =>
    cases j with
    | gap g => exact (noGap g).elim
    | side f => exact old e f

theorem first_gap_options :
    (∀ e f, strictRecords.stage.read e f = triple.stage.read e f) ∧
    (∃ g : Gap strictRecords.sides, g.low = ⟨a,b,midpoint.xy⟩ ∧ g.high = ⟨a,c,midpoint.xz⟩ ∧
      strictRecords.stage.ranks.read (.gap g) (.side ⟨b,c,midpoint.yz⟩) = .lt) ∧
    Midpoint triple.stage a b c :=
  ⟨same_side_decisions, ⟨⟨_,_,midpoint.shorter⟩,rfl,rfl,rfl⟩, midpoint⟩

end ScaleneSpace.FirstFrame
