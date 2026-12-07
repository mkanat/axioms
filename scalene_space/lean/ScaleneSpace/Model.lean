module
public import ScaleneSpace.Magnitude

/-! A qualitative consistency witness. The two labels and decidable point equality
belong only to this model. -/

@[expose] public section
namespace ScaleneSpace.Model

inductive Size where
  | short | long

/-- Distinguish the constructors by substitution into a proposition. -/
theorem Size.short_ne_long : Size.short ≠ .long :=
  fun h => Eq.subst (motive := Size.rec (motive := fun _ => Prop) True False) h True.intro

instance : DecidableEq Size := by
  intro a b
  cases a <;> cases b
  · exact isTrue rfl
  · exact isFalse Size.short_ne_long
  · exact isFalse Size.short_ne_long.symm
  · exact isTrue rfl

def Shorter (a b : Size) : Prop := a = .short ∧ b = .long

theorem sameSize {a b : Size} :
    (¬ Shorter a b ∧ ¬ Shorter b a) ↔ a = b := by
  cases a <;> cases b <;> unfold Shorter <;> decide

structure Labeling (P : Type u) where
  size : Pair P → Size
  reverse : ∀ e, size e.reverse = size e

namespace Labeling
variable (L : Labeling P)

def smaller (e f : Pair P) : Prop := Shorter (L.size e) (L.size f)

theorem tied_iff {e f} : Tied L.smaller e f ↔ L.size e = L.size f := sameSize

theorem compared (e f : Pair P) : Compared L.smaller e f := by
  unfold Compared Tied smaller Shorter
  cases L.size e <;> cases L.size f <;> decide

def ranking : Ranking P where
  lt := L.smaller
  reverse e := L.tied_iff.mpr (L.reverse e).symm
  similarity _ _ _ _ := L.compared _ _
  onScale _ := {
    compare := fun _ _ => L.compared _ _
    strictTrans := fun _ _ _ h k => ⟨h.1, k.2⟩
    tieTrans := fun _ _ _ h k => L.tied_iff.mpr ((L.tied_iff.mp h).trans (L.tied_iff.mp k)) }

/-- The excess of long over short is itself short in this model. -/
def stage : Stage P where
  toRanking := L.ranking
  excess h l r := L.smaller l h ∧ L.size r = .short
  ordered h := h.1
  respectsTies hh hl hr h :=
    ⟨(L.ranking.strict_congr hl hh).mp h.1, (L.tied_iff.mp hr).symm.trans h.2⟩
  exact h k := L.tied_iff.mpr (h.2.trans k.2.symm)

def extendedSize [DecidableEq P] (origin : P) (copied : Size) :
    Pair (Option P) → Size
  | ⟨some a, some b, h⟩ => L.size ⟨a, b, fun eq => h (congrArg some eq)⟩
  | ⟨some a, none, _⟩ | ⟨none, some a, _⟩ => if a = origin then copied else .short
  | ⟨none, none, h⟩ => (h rfl).elim

def extend [DecidableEq P] (origin : P) (copied : Size) : Labeling (Option P) where
  size := L.extendedSize origin copied
  reverse := by
    rintro ⟨a, b, h⟩
    cases a <;> cases b
    · exact (h rfl).elim
    · rfl
    · rfl
    · rename_i x y
      exact L.reverse ⟨x, y, fun eq => h (congrArg some eq)⟩

theorem placement [DecidableEq P] (base copy : Pair P)
    (different : ¬ Tied L.stage.lt base copy) :
    Placement L.stage (L.extend base.first (L.size copy)).stage base copy := by
  let next := L.extend base.first (L.size copy)
  have copied : next.size (Pair.toFresh base.first) = L.size copy := ite_eq_left rfl
  have rest : next.size (Pair.toFresh base.second) = .short := ite_eq_right base.distinct.symm
  refine ⟨fun _ _ => Iff.rfl, fun h => h, next.tied_iff.mpr copied, ?_⟩
  rcases L.compared base copy with h | h | h
  · exact Or.inr ⟨h.1, rest⟩
  · exact (different h).elim
  · exact Or.inl ⟨h.1, rest⟩

end Labeling

def Admitted {P : Type u} (S : Stage P) : Prop :=
  Nonempty (DecidableEq P) ∧ ∃ L : Labeling P, S = L.stage

/-- Every permitted creation can be repeated in the resulting model. -/
theorem creation : CreationByMagnitude (@Admitted.{u}) := by
  rintro P S ⟨⟨dec⟩, L, rfl⟩ base copy h
  letI : DecidableEq P := dec
  let next := L.extend base.first (L.size copy)
  exact ⟨next.stage, ⟨⟨inferInstance⟩, next, rfl⟩, L.placement base copy h⟩

end ScaleneSpace.Model
