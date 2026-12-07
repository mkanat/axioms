module
public import ScaleneSpace.Comparison

/-! Creation by Magnitude (§11). An excess record relates three represented degrees.
Its result is unique up to a tie. A stage need only record witnessed excesses. -/

@[expose] public section
namespace ScaleneSpace

structure Stage (P : Type u) extends Ranking P where
  excess : Pair P → Pair P → Pair P → Prop
  ordered : excess high low result → lt low high
  respectsTies : Tied lt high high' → Tied lt low low' → Tied lt result result' →
    excess high low result → excess high' low' result'
  exact : excess high low r → excess high low s → Tied lt r s

namespace Pair

/-- The old points in an extension have the form `some x`. Only `none` is new. -/
def old (e : Pair P) : Pair (Option P) :=
  ⟨some e.first, some e.second, fun h => e.distinct (Option.some.inj h)⟩

def toFresh (x : P) : Pair (Option P) :=
  ⟨some x, none, fun h =>
    Eq.subst (motive := Option.rec (motive := fun _ => Prop) False (fun _ => True)) h True.intro⟩

end Pair

/-- One permitted placement. The base is presented from the endpoint receiving the copy. -/
structure Placement (S : Stage P) (T : Stage (Option P)) (base copy : Pair P) : Prop where
  preservesOrder : ∀ e f, S.lt e f ↔ T.lt e.old f.old
  preservesExcess : ∀ {h l r}, S.excess h l r → T.excess h.old l.old r.old
  copied : Tied T.lt (Pair.toFresh base.first) copy.old
  remainder : T.excess base.old copy.old (Pair.toFresh base.second) ∨
    T.excess copy.old base.old (Pair.toFresh base.second)

/-- A family of stages obeys §11 when every permitted step yields another stage in it.
Both inputs belong to the source stage. -/
def CreationByMagnitude (admitted : {P : Type u} → Stage P → Prop) : Prop :=
  ∀ {P} {S : Stage P}, admitted S → ∀ base copy : Pair P, ¬ Tied S.lt base copy →
    ∃ T : Stage (Option P), admitted T ∧ Placement S T base copy

namespace Placement
variable {S : Stage P} {T : Stage (Option P)} {base copy : Pair P} (step : Placement S T base copy)
include step

theorem preservesTies (e f) : Tied S.lt e f ↔ Tied T.lt e.old f.old :=
  ⟨fun h => ⟨fun k => h.1 ((step.preservesOrder e f).mpr k),
              fun k => h.2 ((step.preservesOrder f e).mpr k)⟩,
   fun h => ⟨fun k => h.1 ((step.preservesOrder e f).mp k),
              fun k => h.2 ((step.preservesOrder f e).mp k)⟩⟩

theorem excess_base_over_copy (h : S.lt copy base) :
    T.excess base.old copy.old (Pair.toFresh base.second) := by
  rcases step.remainder with r | r
  · exact r
  · exact ((T.tiedRefl base.old).1
      (T.strictTrans (T.ordered r) ((step.preservesOrder copy base).mp h))).elim

theorem excess_copy_over_base (h : S.lt base copy) :
    T.excess copy.old base.old (Pair.toFresh base.second) := by
  rcases step.remainder with r | r
  · exact ((T.tiedRefl copy.old).1
      (T.strictTrans (T.ordered r) ((step.preservesOrder base copy).mp h))).elim
  · exact r

end Placement

/-- If the only points are the base endpoints, every available difference ties with the base. -/
theorem onlyEndpoints (R : Ranking P) (base copy : Pair P)
    (only : ∀ x, x = base.first ∨ x = base.second) : Tied R.lt base copy := by
  obtain ⟨a, b, ab⟩ := base
  obtain ⟨x, y, xy⟩ := copy
  rcases only x with hx | hx <;> rcases only y with hy | hy
  · exact (xy (hx.trans hy.symm)).elim
  · subst x; subst y; exact R.tiedRefl _
  · subst x; subst y; exact R.reverse _
  · exact (xy (hx.trans hy.symm)).elim

/-- Record one exact excess and all changes of representative of its three degrees. -/
def Stage.record (R : Ranking P) (high low result : Pair P) (ordered : R.lt low high) :
    Stage P where
  toRanking := R
  excess h l r := Tied R.lt high h ∧ Tied R.lt low l ∧ Tied R.lt result r
  ordered h := (R.strict_congr h.2.1 h.1).mp ordered
  respectsTies hh hl hr h := ⟨R.tieTrans h.1 hh, R.tieTrans h.2.1 hl, R.tieTrans h.2.2 hr⟩
  exact h k := R.tieTrans h.2.2.symm k.2.2

/-- Ordering alone leaves the excess undetermined, even when both candidate results exist. -/
theorem excess_undetermined (R : Ranking P) {small middle large : Pair P}
    (sm : R.lt small middle) (ml : R.lt middle large) :
    ∃ S T : Stage P, S.toRanking = R ∧ T.toRanking = R ∧
      S.excess large small small ∧ T.excess large small middle ∧ ¬ T.excess large small small := by
  have sl := R.strictTrans sm ml
  exact ⟨Stage.record R large small small sl, Stage.record R large small middle sl,
    rfl, rfl, ⟨R.tiedRefl _, R.tiedRefl _, R.tiedRefl _⟩,
    ⟨R.tiedRefl _, R.tiedRefl _, R.tiedRefl _⟩, fun h => h.2.2.2 sm⟩

end ScaleneSpace
