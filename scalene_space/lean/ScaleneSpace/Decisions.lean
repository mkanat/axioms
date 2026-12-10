module
public import ScaleneSpace.Gaps

/-! The two ranking decisions after a creation (§11.5). The intermediate stage
has all the new point differences and only the already recorded gaps. -/

@[expose] public section
namespace ScaleneSpace

inductive Entity (P : Type u) (Agent : Type v := PUnit) where
  | observer (who : Observer Agent)
  | point (p : P)

def Observer.create (_ : Observer Agent) (P : Type u) : Created P := none

theorem Observer.fresh (o : Observer Agent) (x : P) : some x ≠ o.create P := old_ne_fresh x

theorem Observer.created_ne_observer (o : Observer Agent) (P : Type u) :
    Entity.point (o.create P) ≠ Entity.observer o :=
  fun h => Eq.subst (motive := fun e => match e with | .point _ => True | .observer _ => False) h True.intro

abbrev Prior (S : Stage P) := Sum (Side (Created P)) (Gap S.toSides)

def priorItem (S : Stage P) : Item S.toSides → Prior S
  | .side e => .inl (e.map some Option.some.inj)
  | .gap g => .inr g

structure SideDecision (S : Stage P) where
  sides : Sides (Created P)
  oldSides : ∀ e f, sides.read (e.map some Option.some.inj) (f.map some Option.some.inj) = S.read e f
  table : Table (Prior S)
  sideRank : ∀ e f, table.read (.inl e) (.inl f) = sides.read e f
  preserves : ∀ i j, table.read (priorItem S i) (priorItem S j) = S.ranks.read i j

def finalItem {S : Stage P} {T : Stage (Created P)}
    (old : ∀ e f, T.read (e.map some Option.some.inj) (f.map some Option.some.inj) = S.read e f) :
    Prior S → Item T.toSides
  | .inl e => .side e
  | .inr g => .gap ⟨_,_,(old g.low g.high).trans g.ordered⟩

structure Completes {S : Stage P} (D : SideDecision S) (T : Stage (Created P)) : Prop where
  agreed : ∀ e f, T.read e f = D.sides.read e f
  ranks : let view := finalItem (S := S) (T := T) (fun e f => (agreed _ _).trans (D.oldSides e f))
          ∀ i j, T.ranks.read (view i) (view j) = D.table.read i j

theorem decision_order (S : Stage P) (T : Stage (Created P)) :
    Placement S T ↔ ∃ D : SideDecision S, Completes D T := by
  constructor
  · intro step
    let view := finalItem (T := T) step.sides
    let D : SideDecision S := {
      sides := T.toSides, oldSides := step.sides, table := T.ranks.pullback view
      sideRank := T.sideRank
      preserves := by intro i j; have h := step.items i j; cases i <;> cases j <;> exact h }
    exact ⟨D,fun _ _ => rfl,fun _ _ => rfl⟩
  · rintro ⟨D,complete⟩
    refine ⟨fun e f => (complete.agreed _ _).trans (D.oldSides e f), ?_⟩
    dsimp only
    intro i j
    have h := (complete.ranks (priorItem S i) (priorItem S j)).trans (D.preserves i j)
    cases i <;> cases j <;> exact h

end ScaleneSpace
