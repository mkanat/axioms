import RelationalSpace.Constructible.MarkedPlane
import RelationalSpace.Constructible.PublicSeeds

/-! Two histories of actual creations with the same public input. The sender
chooses a finite mark record. The receiver sees the three frame creations and
the resulting point. Both histories then place the same base midpoint. -/

open RelationalSpace

namespace RelationalCrypto.PresentedPoint
open RatioPlane
open PublicSeeds (Label)

inductive Choice | shorter | longer

private def mark := Ruler.origin ([] : List Unit)

/-- Place an actual creation at one equal subdivision of the base. The initial
mark is the numerator and the nonempty block sets the denominator. -/
private def subdivision (tail : List Unit) : Address Unit :=
  (⟨[mark],[],mark,tail⟩,Record.blank mark)

private def tail : Choice → List Unit
  | .shorter => [mark,mark,mark,mark]
  | .longer => [mark,mark]

def sent (choice : Choice) := Stage.place equilateralSeed (subdivision (tail choice))

def shown (choice : Choice) : Label → (sent choice).stage.Point
  | .origin => (sent choice).old (some (some ()))
  | .unit => (sent choice).old (some none)
  | .third => (sent choice).old none
  | .seed => (sent choice).point

def oldLess (choice : Choice) (a b c d : Label) : Bool :=
  let p := shown choice
  Stage.less (sent choice).stage (p a,p b) (p c,p d)

def oldEqual (choice : Choice) (a b c d : Label) : Bool :=
  let p := shown choice
  Stage.equal (sent choice).stage (p a,p b) (p c,p d)

def oldIdentity (choice : Choice) (a b : Label) : Bool :=
  decide (shown choice a = shown choice b)

def midpoint (choice : Choice) := Stage.place (sent choice).stage (subdivision [mark])

theorem midpoint_position (choice : Choice) :
    Stage.coords (midpoint choice).stage (midpoint choice).point = (1/2,0) := by
  cases choice <;> decide +kernel

theorem midpoint_fresh (choice : Choice) (p : Label) :
    (midpoint choice).point ≠ (midpoint choice).old (shown choice p) := by
  cases choice <;> cases p <;> decide +kernel

def afterMidpoint (choice : Choice) : Bool :=
  let out := midpoint choice
  let point := out.old (shown choice .seed)
  Stage.less out.stage (point,out.point) (point,out.old (shown choice .origin))

theorem same_identities : oldIdentity .shorter = oldIdentity .longer := by
  funext a b
  cases a <;> cases b <;> decide +kernel

private def value : Choice → ℚ | .shorter => 1/5 | .longer => 1/3

private theorem shown_coords (choice : Choice) (p : Label) :
    Stage.coords (sent choice).stage (shown choice p) = PublicSeeds.point (value choice) p := by
  cases choice <;> cases p <;> decide +kernel

private theorem less_as_table (choice : Choice) (a b c d : Label) :
    oldLess choice a b c d = true ↔ PublicSeeds.table (value choice) a b c d := by
  change Stage.less _ _ _ = true ↔ _
  rw [Stage.less_iff]
  simp only [shown_coords]
  rfl

private theorem equal_as_table (choice : Choice) (a b c d : Label) :
    oldEqual choice a b c d = true ↔
      ¬ PublicSeeds.table (value choice) a b c d ∧ ¬ PublicSeeds.table (value choice) c d a b := by
  change Stage.equal _ _ _ = true ↔ _
  rw [Stage.equal_iff]
  simp only [shown_coords]
  rfl

private theorem all_old (a b c d : Label) : oldLess .shorter a b c d = oldLess .longer a b c d ∧
    oldEqual .shorter a b c d = oldEqual .longer a b c d := by
  constructor <;> apply Bool.eq_iff_iff.mpr
  · simp only [less_as_table, value, PublicSeeds.same_table]
  · simp only [equal_as_table, value, PublicSeeds.same_table]

/-- All answers available on the presented creations agree, including identity
and every tie. The new midpoint requires opposite comparisons. -/
theorem public_views : oldIdentity .shorter = oldIdentity .longer ∧
    oldLess .shorter = oldLess .longer ∧ oldEqual .shorter = oldEqual .longer ∧
    afterMidpoint .shorter = false ∧ afterMidpoint .longer = true :=
  ⟨same_identities,funext fun a => funext fun b => funext fun c => funext fun d => (all_old a b c d).1,
    funext fun a => funext fun b => funext fun c => funext fun d => (all_old a b c d).2,
    by decide +kernel,by decide +kernel⟩

/-- No function of the receiver's complete initial Axiom 3 and 4 answers can
give the sender-consistent comparison in both histories. -/
theorem no_initial_view_rule (answer : (Label → Label → Bool) →
    (Label → Label → Label → Label → Bool) → (Label → Label → Label → Label → Bool) → Bool) :
    ¬ ∀ choice, answer (oldIdentity choice) (oldLess choice) (oldEqual choice) = afterMidpoint choice := by
  intro correct
  obtain ⟨ids,lt,eq,lo,hi⟩ := public_views
  apply Bool.false_ne_true
  calc
    false = afterMidpoint .shorter := lo.symm
    _ = answer (oldIdentity .shorter) (oldLess .shorter) (oldEqual .shorter) := (correct _).symm
    _ = answer (oldIdentity .longer) (oldLess .longer) (oldEqual .longer) :=
      by rw [ids,lt,eq]
    _ = afterMidpoint .longer := correct _
    _ = true := hi

end RelationalCrypto.PresentedPoint
