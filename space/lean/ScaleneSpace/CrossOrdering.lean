module
public import ScaleneSpace.CrossConstruction

/-! The choices determine all comparisons on the five labels. -/

@[expose] public section
namespace ScaleneSpace.Cross
open Five

def representative (L : Labels Five P) : Degree → Side P
  | .arm => L.ab | .cross => L.ad | .diameter => L.ac

section
variable {L : Labels Five P} {S : Stage P} (h : ScaleneSpace.CrossChoices S L)
include h

private theorem side_class (x y : Five) (ne : x ≠ y) :
    S.read (L.edge x y ne) (representative L (degree x y)) = .eq := by
  have bc := S.tie_symm h.base.equalParts
  have be := S.tieTrans h.otherArm h.firstArm
  have ae := S.tieTrans h.otherBalanced h.equalCross
  have cd := S.tie_symm h.balanced
  have rev {s t : Side P} (eq : S.read s t = .eq) :
      S.read s.reverse t = .eq := S.tieTrans (S.tie_symm (S.symmetric s)) eq
  cases x <;> cases y <;> first
    | exact (ne rfl).elim
    | exact S.diag _
    | exact h.firstArm
    | exact h.diameter
    | exact h.equalCross
    | exact bc
    | exact be
    | exact ae
    | exact cd
    | exact S.tie_symm (S.symmetric L.ab)
    | exact S.tie_symm (S.symmetric L.ac)
    | exact S.tie_symm (S.symmetric L.ad)
    | exact rev h.firstArm
    | exact rev h.diameter
    | exact rev h.equalCross
    | exact rev bc
    | exact rev be
    | exact rev ae
    | exact rev cd

/-- Ties and strict comparisons among the three side degrees. -/
private theorem side_read (i j : Degree) :
    S.read (representative L i) (representative L j) = Strip.read (row i) (row j) := by
  have gt {i j : Side P} (lt : S.read i j = .lt) : S.read j i = .gt :=
    (S.flip i j).trans (congrArg Ordering.swap lt)
  cases i <;> cases j <;> first
    | exact S.diag _
    | exact h.short
    | exact h.long
    | exact h.base.shorter
    | exact gt h.short
    | exact gt h.long
    | exact gt h.base.shorter

end

inductive Rank where | smallGap | largeGap | arm | cross | diameter

def Rank.row : Rank → Strip.Record
  | .smallGap => [()] | .largeGap => [(),()] | .arm => Cross.row .arm
  | .cross => Cross.row .cross | .diameter => Cross.row .diameter

def Rank.item {S : Stage P} {L : Labels Five P} (h : ScaleneSpace.CrossChoices S L) :
    Rank → Item S.toSides
  | .smallGap => .gap ⟨_,_,h.short⟩
  | .largeGap => .gap ⟨_,_,h.long⟩
  | .arm => .side L.ab | .cross => .side L.ad | .diameter => .side L.ac

theorem rank_read {S : Stage P} {L : Labels Five P} (h : ScaleneSpace.CrossChoices S L)
    (i j : Rank) : S.ranks.read (i.item h) (j.item h) = Strip.read i.row j.row := by
  have first := h.split
  have second := h.gap_below_unit
  have third := (S.sideRank L.ab L.ad).trans h.short
  have fourth := (S.sideRank L.ad L.ac).trans h.long
  have later {i j : Item S.toSides} (lt : S.ranks.read i j = .lt) :
      S.ranks.read j i = .gt := (S.ranks.flip i j).trans (congrArg Ordering.swap lt)
  have ac := S.ranks.strictTrans first second
  have bd := S.ranks.strictTrans second third
  have ce := S.ranks.strictTrans third fourth
  have ad := S.ranks.strictTrans ac third
  have be := S.ranks.strictTrans bd fourth
  have ae := S.ranks.strictTrans ad fourth
  cases i <;> cases j <;> first | exact S.ranks.diag _ | assumption |
    (apply later; assumption)

/-- All earlier ranks and all new gap ranks agree with the finite construction
whenever the Observer makes the specified choices. -/
theorem full_ordering {S : Stage P} {L : Labels Five P} (h : ScaleneSpace.CrossChoices S L) :
    Preservation (records id).stage S L.point L.injective := by
  have side (s : Side Five) := side_class h s.first s.second s.distinct
  have sides (s t : Side Five) : S.read (s.map L.point L.injective) (t.map L.point L.injective) =
      (records id).stage.read s t :=
    (S.congr (side s) (side t)).trans (side_read h _ _)
  refine ⟨sides,?_⟩
  let lift : Item (records id).sides → Item S.toSides
    | .side s => .side (s.map L.point L.injective)
    | .gap g => .gap ⟨_,_,(sides _ _).trans g.ordered⟩
  have allRanks (i : Item (records id).sides) : ∃ k : Rank,
      S.ranks.read (lift i) (k.item h) = .eq ∧ (records id).value i = k.row := by
    cases i with
    | side s =>
      have tie := (S.sideRank _ _).trans (side s)
      change S.ranks.read (.side _) (.side (representative L (degree s.first s.second))) = .eq at tie
      change ∃ k : Rank, S.ranks.read (.side _) (k.item h) = .eq ∧ row (degree s.first s.second) = k.row
      cases eq : degree s.first s.second <;> rw [eq] at tie
      · exact ⟨.arm,tie,rfl⟩
      · exact ⟨.cross,tie,rfl⟩
      · exact ⟨.diameter,tie,rfl⟩
    | gap g =>
      obtain ⟨s,t,lt⟩ := g
      let u := s.map L.point L.injective
      let v := t.map L.point L.injective
      have ordered := (sides s t).trans lt
      have low := side s
      have high := side t
      change Strip.read (row (degree s.first s.second)) (row (degree t.first t.second)) = .lt at lt
      change ∃ k : Rank, S.ranks.read (.gap ⟨u,v,ordered⟩) (k.item h) = .eq ∧
        Strip.gap (row (degree s.first s.second)) (row (degree t.first t.second)) = k.row
      cases hs : degree s.first s.second <;> cases ht : degree t.first t.second <;>
        rw [hs,ht] at lt <;> rw [hs] at low <;> rw [ht] at high <;> first
        | separate_outcomes
        | exact ⟨.smallGap,S.substitute _ _ low high,rfl⟩
        | exact ⟨.largeGap,S.substitute _ _ low high,rfl⟩
        | exact ⟨.arm,S.ranks.tieTrans (S.substitute _ ⟨_,_,h.base.shorter⟩ low high)
            (S.ranks.tieTrans h.base.fills ((S.sideRank _ _).trans (S.tie_symm h.base.equalParts))),rfl⟩
  dsimp only
  intro i j
  obtain ⟨x,ix,rx⟩ := allRanks i
  obtain ⟨y,jy,ry⟩ := allRanks j
  have result : S.ranks.read (lift i) (lift j) = Strip.read ((records id).value i) ((records id).value j) := by
    rw [rx,ry]; exact (S.ranks.congr ix jy).trans (rank_read h x y)
  cases i <;> cases j <;> exact result

end ScaleneSpace.Cross
