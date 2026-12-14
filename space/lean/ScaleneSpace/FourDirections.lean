module
public import ScaleneSpace.Perpendicular

@[expose] public section
namespace ScaleneSpace
inductive Five where | a | b | c | d | e
open Five
macro "distinct_five" : tactic => `(tactic| (intro h; first
  | exact Eq.subst (motive := Five.rec (motive := fun _ => Prop) True False False False False) h True.intro
  | exact Eq.subst (motive := Five.rec (motive := fun _ => Prop) False True False False False) h True.intro
  | exact Eq.subst (motive := Five.rec (motive := fun _ => Prop) False False True False False) h True.intro
  | exact Eq.subst (motive := Five.rec (motive := fun _ => Prop) False False False True False) h True.intro))


/-- Labels for the existing points, interpreted injectively at the current stage. -/
structure Labels (I P : Type) where
  point : I → P
  injective : ∀ {x y}, point x = point y → x = y

def Labels.edge (L : Labels I P) (x y : I) (h : x ≠ y) : Side P :=
  ⟨L.point x,L.point y,fun k => h (L.injective k)⟩

namespace Labels
variable (L : Labels Five P)
abbrev ab := L.edge a b (by distinct_five)
abbrev ac := L.edge a c (by distinct_five)
abbrev ad := L.edge a d (by distinct_five)
abbrev ae := L.edge a e (by distinct_five)
abbrev bd := L.edge b d (by distinct_five)
abbrev be := L.edge b e (by distinct_five)
abbrev cd := L.edge c d (by distinct_five)
abbrev ce := L.edge c e (by distinct_five)
abbrev de := L.edge d e (by distinct_five)
end Labels

/-- The specified comparisons, with no incidence or uniqueness conclusions assumed. -/
structure CrossChoices (S : Stage P) (L : Labels Five P) : Prop where
  base : Midpoint S (L.point a) (L.point b) (L.point c)
  firstArm : S.read L.bd L.ab = .eq
  short : S.read L.ab L.ad = .lt
  balanced : S.read L.ad L.cd = .eq
  long : S.read L.ad L.ac = .lt
  split : S.ranks.read (.gap ⟨_,_,short⟩) (.gap ⟨_,_,long⟩) = .lt
  otherArm : S.read L.be L.bd = .eq
  diameter : S.read L.de L.ac = .eq
  otherBalanced : S.read L.ae L.ce = .eq
  equalCross : S.read L.ce L.ad = .eq

namespace CrossChoices
variable {S : Stage P} {L : Labels Five P} (h : CrossChoices S L)
include h

theorem gap_below_unit :
    S.ranks.read (.gap ⟨_,_,h.long⟩) (.side L.ab) = .lt := by
  let split : Split S.toSides := ⟨L.ab,L.ad,L.ac,h.short,h.long⟩
  exact S.ranks.strict_tied (S.nested split).2
    (S.ranks.tieTrans h.base.fills ((S.sideRank _ _).trans (S.tie_symm h.base.equalParts)))

theorem shared_midpoint : Midpoint S (L.point d) (L.point b) (L.point e) := by
  have arm := S.tieTrans (S.tie_symm (S.symmetric L.bd)) h.firstArm
  have short := (S.congr arm h.diameter).trans h.base.shorter
  have parts := S.tieTrans (S.tie_symm (S.symmetric L.bd)) (S.tie_symm h.otherArm)
  have sub := S.substitute ⟨L.bd.reverse,L.de,short⟩ ⟨L.ab,L.ac,h.base.shorter⟩ arm h.diameter
  have bcbe := S.tieTrans (S.tie_symm h.base.equalParts)
    (S.tieTrans (S.tie_symm h.firstArm) (S.tie_symm h.otherArm))
  exact ⟨⟨L.bd.distinct.symm,L.de.distinct,L.be.distinct,short,
    S.ranks.tieTrans sub (S.ranks.tieTrans h.base.fills ((S.sideRank _ _).trans bcbe))⟩,parts⟩

theorem perpendicular_rulers (linear : LinearConsistency S) :
    Perpendicular S (L.point a) (L.point b) (L.point c) (L.point d) ∧
    Perpendicular S (L.point a) (L.point b) (L.point c) (L.point e) ∧
    Perpendicular S (L.point d) (L.point b) (L.point e) (L.point a) ∧
    Perpendicular S (L.point d) (L.point b) (L.point e) (L.point c) := by
  have reverseTie {x y : Side P} (k : S.read x y = .eq) : S.read x.reverse y.reverse = .eq :=
    (S.congr (S.symmetric x) (S.symmetric y)).symm.trans k
  exact ⟨perpendicular_of_tie linear h.base L.bd.distinct L.ad.distinct L.cd.distinct h.balanced,
    perpendicular_of_tie linear h.base L.be.distinct L.ae.distinct L.ce.distinct h.otherBalanced,
    perpendicular_of_tie linear h.shared_midpoint L.ab.distinct.symm L.ad.distinct.symm L.ae.distinct.symm
      (reverseTie (S.tie_symm (S.tieTrans h.otherBalanced h.equalCross))),
    perpendicular_of_tie linear h.shared_midpoint h.base.yz L.cd.distinct.symm L.ce.distinct.symm
      (reverseTie (S.tieTrans (S.tie_symm h.balanced) (S.tie_symm h.equalCross)))⟩

theorem unique_opposite [DecidableEq P] (linear : LinearConsistency S) {p : P}
    (beyond : Between S (L.point d) (L.point b) p)
    (unit : S.read ⟨L.point b,p,beyond.yz⟩ L.bd = .eq) : p = L.point e :=
  opposite_unique linear ⟨beyond,S.tieTrans (S.tie_symm (S.symmetric L.bd)) (S.tie_symm unit)⟩
    h.shared_midpoint
end CrossChoices

theorem Births.unique_opposite (history : Births P) {S : Stage P} {L : Labels Five P}
    (h : CrossChoices S L) (linear : LinearConsistency S) {p : P}
    (beyond : Between S (L.point d) (L.point b) p)
    (unit : S.read ⟨L.point b,p,beyond.yz⟩ L.bd = .eq) : p = L.point e := by
  letI := history.pointEquality
  exact h.unique_opposite linear beyond unit

end ScaleneSpace
