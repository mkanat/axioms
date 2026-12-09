module
public import ScaleneSpace.Gaps

/-! §14. All incidence predicates use only the points of this stage. -/

@[expose] public section
namespace ScaleneSpace
variable {P : Type u} (S : Stage P)

structure Between (x y z : P) : Prop where
  xy : x ≠ y
  xz : x ≠ z
  yz : y ≠ z
  shorter : S.read ⟨x,y,xy⟩ ⟨x,z,xz⟩ = .lt
  fills : S.ranks.read (.gap ⟨_,_,shorter⟩) (.side ⟨y,z,yz⟩) = .eq

structure Midpoint (x y z : P) : Prop extends Between S x y z where
  equalParts : S.read ⟨x,y,xy⟩ ⟨y,z,yz⟩ = .eq

variable {S}
namespace Between
variable {x y z : P} (h : Between S x y z)

include h

theorem other_shorter : S.read ⟨y,z,h.yz⟩ ⟨x,z,h.xz⟩ = .lt := by
  rw [← S.sideRank]
  exact S.ranks.tied_strict (S.ranks.tie_symm h.fills) (S.smaller _)

theorem reverse : Between S z y x := by
  let ab : Side P := ⟨x,y,h.xy⟩
  let bc : Side P := ⟨y,z,h.yz⟩
  let ac : Side P := ⟨x,z,h.xz⟩
  have small : S.read bc.reverse ac.reverse = .lt :=
    (S.congr (S.symmetric bc) (S.symmetric ac)).symm.trans h.other_shorter
  refine ⟨h.yz.symm, h.xz.symm, h.xy.symm, small, ?_⟩
  have fills := (S.complement ab bc ac h.shorter h.other_shorter).symm.trans h.fills
  have same := S.substitute ⟨bc,ac,h.other_shorter⟩ ⟨bc.reverse,ac.reverse,small⟩
    (S.symmetric bc) (S.symmetric ac)
  exact (S.ranks.congr same ((S.sideRank ab ab.reverse).trans (S.symmetric ab))).symm.trans fills

/-- A straight triple has only one middle point: its outer side is strictly greatest. -/
theorem excludes_other : ¬ Between S x z y := fun k => S.asymm h.shorter k.shorter

end Between

theorem Midpoint.reverse {x y z : P} (m : Midpoint S x y z) : Midpoint S z y x :=
  ⟨m.toBetween.reverse, (S.congr (S.symmetric _) (S.symmetric _)).symm.trans
    (S.tie_symm m.equalParts)⟩

def Straight (S : Stage P) (x y z : P) : Prop :=
  Between S x y z ∨ Between S y z x ∨ Between S z x y

def Line (S : Stage P) (marks : P → Prop) : Prop :=
  ∀ x y z, marks x → marks y → marks z → x ≠ y → x ≠ z → y ≠ z → Straight S x y z

/-- This is the only position principle in §14. No position test or coordinate map is assumed. -/
def NonCoincidence (samePosition : P → P → Prop) : Prop := ∀ x y, samePosition x y → x = y

inductive Four where | a | b | c | d

structure Chain (I : Type u) where
  before : I → I → Prop
  irrefl : ∀ x, ¬ before x x
  trans : ∀ {x y z}, before x y → before y z → before x z
  total : ∀ {x y}, x ≠ y → before x y ∨ before y x

def Aligned (S : Stage P) (p : I → P) (o : Chain I) : Prop :=
  ∀ {x y z}, o.before x y → o.before y z → Between S (p x) (p y) (p z)

def LinearConsistency (S : Stage P) : Prop :=
  ∀ p : Four → P, (∀ {i j}, p i = p j → i = j) →
    Straight S (p .a) (p .b) (p .c) → Straight S (p .a) (p .c) (p .d) →
    ∃ o : Chain Four, Aligned S p o

namespace Aligned
variable {o : Chain I} {p : I → P}

theorem interior (align : Aligned S p o) {x y z}
    (h : Between S (p x) (p y) (p z)) (xz : o.before x z) :
    o.before x y ∧ o.before y z := by
  have xy := o.total (fun e => h.xy (congrArg p e))
  have yz := o.total (fun e => h.yz (congrArg p e))
  rcases xy with xy | yx
  · rcases yz with yz | zy
    · exact ⟨xy, yz⟩
    · exact (h.excludes_other (align xz zy)).elim
  · exact (h.reverse.excludes_other (align yx xz).reverse).elim

theorem no_distinct_midpoints (align : Aligned S p o) {a b c d}
    (m : Midpoint S (p a) (p b) (p c)) (n : Midpoint S (p a) (p d) (p c)) (ne : b ≠ d) : False := by
  have oriented {a b c d : I} (ac : o.before a c) (bd : o.before b d)
      (m : Midpoint S (p a) (p b) (p c)) (n : Midpoint S (p a) (p d) (p c)) : False := by
    have ⟨ab, _⟩ := align.interior m.toBetween ac
    have ⟨_, dc⟩ := align.interior n.toBetween ac
    have left := (align ab bd).shorter
    have right := (align bd dc).other_shorter
    have bad := (S.congr m.equalParts n.equalParts).symm
    exact S.asymm (bad.trans left) right
  -- A strict chain only provides comparisons for distinct marks.
  rcases o.total (fun e => m.xz (congrArg p e)) with ac | ca <;>
    rcases o.total ne with bd | db
  · exact oriented ac bd m n
  · exact oriented ac db n m
  · exact oriented ca bd m.reverse n.reverse
  · exact oriented ca db n.reverse m.reverse
end Aligned

/-- Inject the four roles only in the case of four genuinely distinct points. -/
def Four.name (a b c d : P) : Four → P
  | .a => a | .b => b | .c => c | .d => d

theorem Four.name_injective {a b c d : P} (ab : a ≠ b) (ac : a ≠ c) (ad : a ≠ d)
    (bc : b ≠ c) (bd : b ≠ d) (cd : c ≠ d) :
    ∀ {i j}, Four.name a b c d i = Four.name a b c d j → i = j := by
  intro i j h
  cases i <;> cases j <;> simp only [Four.name] at h <;> first
    | rfl
    | contradiction
    | exact (ab h.symm).elim
    | exact (ac h.symm).elim
    | exact (ad h.symm).elim
    | exact (bc h.symm).elim
    | exact (bd h.symm).elim
    | exact (cd h.symm).elim

theorem no_distinct_midpoints (linear : LinearConsistency S) {a b c d : P}
    (m : Midpoint S a b c) (n : Midpoint S a d c) (bd : b ≠ d) : False := by
  let p := Four.name a b c d
  obtain ⟨o, align⟩ := linear p (Four.name_injective m.xy m.xz n.xy m.yz bd n.yz.symm)
    (.inl m.toBetween) (.inr (.inl n.toBetween.reverse))
  exact align.no_distinct_midpoints (a := .a) (b := .b) (c := .c) (d := .d) m n (fun h => bd (congrArg p h))

theorem midpoint_unique [DecidableEq P] (linear : LinearConsistency S) {a b c d : P}
    (m : Midpoint S a b c) (n : Midpoint S a d c) : b = d := by
  by_cases h : b = d
  · exact h
  · exact (no_distinct_midpoints linear m n h).elim

/-- Re-reading the preserved comparisons transports an old midpoint to the new stage. -/
theorem Preservation.midpoint {T : Stage Q} {f : P → Q} {inj : ∀ {x y}, f x = f y → x = y}
    (step : Preservation S T f inj) {a b c} (m : Midpoint S a b c) :
    Midpoint T (f a) (f b) (f c) := by
  let ab : Side P := ⟨a,b,m.xy⟩
  let ac : Side P := ⟨a,c,m.xz⟩
  let bc : Side P := ⟨b,c,m.yz⟩
  have strict := (step.sides ab ac).trans m.shorter
  have fills := (step.items (.gap ⟨ab,ac,m.shorter⟩) (.side bc)).trans m.fills
  exact ⟨⟨(ab.map f inj).distinct, (ac.map f inj).distinct, (bc.map f inj).distinct, strict, fills⟩,
    (step.sides ab bc).trans m.equalParts⟩

/-- On the first side ranking both gaps have the same rank by substitution. -/
theorem first_gap_tie {a b c : P} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (tied : S.read ⟨a,b,ab⟩ ⟨b,c,bc⟩ = .eq)
    (lt : S.read ⟨a,b,ab⟩ ⟨a,c,ac⟩ = .lt) :
    S.ranks.read (.gap ⟨_,_,lt⟩) (.gap ⟨_,_,S.tied_strict (S.tie_symm tied) lt⟩) = .eq :=
  S.substitute _ _ tied (S.diag _)

/-- The two possible gap outcomes on the first isosceles triple. -/
theorem midpoint_choice {a b c : P} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (equalParts : S.read ⟨a,b,ab⟩ ⟨b,c,bc⟩ = .eq)
    (shorter : S.read ⟨a,b,ab⟩ ⟨a,c,ac⟩ = .lt) :
    let g : Gap S.toSides := ⟨_,_,shorter⟩
    S.ranks.read (.gap g) (.side ⟨b,c,bc⟩) = .lt ∨ Midpoint S a b c := by
  dsimp only
  cases q : S.ranks.read (.gap ⟨_,_,shorter⟩) (.side ⟨b,c,bc⟩) with
  | lt => exact .inl rfl
  | eq => exact .inr ⟨⟨ab,ac,bc,shorter,q⟩,equalParts⟩
  | gt => exact (S.triangle a b c ab ac bc shorter q).elim

end ScaleneSpace
