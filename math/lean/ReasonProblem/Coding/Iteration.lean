import ReasonProblem.Coding.Formula
import ReasonProblem.Interpreter.Spelling

/-! Every finite iteration of a described numerical operation has an
arithmetic description, including the pairing code used to write programs. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Digits

def RowOf (f : Count → Count) (n x y : Count) :=
  ∃ b z, At b z zero x ∧ At b z n y ∧
    ∀ i, i <ₙ n → ∃ v, At b z i v ∧ At b z (next i) (f v)

theorem iteration (f : Count → Count) (n x y : Count) :
    RowOf f n x y ↔ Attach.iterate x f n = y := by
  constructor
  · rintro ⟨b,z,h,k,a⟩
    have steps : ∀ i, i ≤ₙ n → At b z i (Attach.iterate x f i) := by
      refine Attach.every (fun i => i ≤ₙ n → At b z i (Attach.iterate x f i)) (fun _ => h) ?_
      intro i ih t
      obtain ⟨v,e,g⟩ := a i t
      have p := (ih ((le_next i).chain t)).unique e
      rw [Attach.pair_at,p]
      exact g
    exact (steps n (le_self _)).unique k
  rintro rfl
  obtain ⟨b,z,l⟩ := row (Attach.iterate x f) (next n)
  exact ⟨b,z,l _ (lt_next.mpr (first _)),l _ (before _),
    fun i h => ⟨_,l _ (lt_next.mpr h.le),l (next i) h.keep⟩⟩

abbrev Numeric (F : Count → Count) :=
  ∀ {V : Type} {f : Env V → Count}, Names f → Names (fun ρ => F (f ρ))

namespace Names
variable {V : Type} {m g i f v : Env V → Count}

/-- Keep the calculation of a remainder in one equation. Binding
the four inputs avoids copying the whole formula for a complex digit. -/
private def digitAt (b x i u : V) :
    States (fun ρ : Env V => At (ρ b) (ρ x) (ρ i) (ρ u)) := by
  unfold At Lt Le Digits.Matches
  apply States.both
  · apply States.someValue
    exact States.equation (.add (.step (.var (some u))) (.var none)) (.var (some b))
  apply States.someValue
  apply States.someValue
  let m : Expr (Option (Option V)) :=
    .step (.mul (.step (.var (some (some i)))) (.var (some (some b))))
  exact States.equation (.add (.mul (.var (some none)) m) (.var (some (some x))))
    (.add (.mul (.var none) m) (.var (some (some u))))

def digit (b : Names m) (z : Names g) (p : Names i) (q : Names v) :
    States (fun ρ => At (m ρ) (g ρ) (i ρ) (v ρ)) :=
  States.use (R := fun ρ a => At a (g ρ) (i ρ) (v ρ)) b <|
  States.use (R := fun ρ x => At (here ρ) x (i (outer ρ)) (v (outer ρ))) z.up <|
  States.use (R := fun ρ j => At (here (outer ρ)) (here ρ) j (v (outer (outer ρ)))) p.up.up <|
  States.use (R := fun ρ u => At (here (outer (outer ρ))) (here (outer ρ)) (here ρ) u)
    q.up.up.up (digitAt (some (some (some none))) (some (some none)) (some none) none)

def iterate {F : Count → Count} (op : Numeric F) (a : Names f) (t : Names i) :
    Names (fun ρ => Attach.iterate (f ρ) F (i ρ)) := by
  constructor
  apply States.byIff (P := fun ρ => RowOf F (i (outer ρ)) (f (outer ρ)) (here ρ)) _
    (fun _ => iteration _ _ _ _)
  unfold RowOf
  apply States.someValue
  apply States.someValue
  apply States.both (digit last.up last base a.up.up.up)
  apply States.both (digit last.up last t.up.up.up last.up.up)
  apply States.every
  · intro ρ
    exact Double.bounded _ _
  apply States.gives (last.lt t.up.up.up.up)
  apply States.someValue
  exact (digit last.up.up.up last.up.up last.up last).both
    (digit last.up.up.up last.up.up last.up.more (op last))

private def coupleBody (a : Names f) (b : Names g) :
    Names (fun ρ => Selection.key (f ρ) (g ρ)) :=
  iterate (F := Selection.front false) (fun v => v.add v) (b.add b).more a

def couple (a : Names f) (b : Names g) :
    Names (fun ρ => Selection.key (f ρ) (g ρ)) :=
  letIn (F := fun ρ x => Selection.key x (g ρ)) a <|
    letIn (F := fun ρ y => Selection.key (here ρ) y) b.up (last.up.coupleBody last)

def literal (a : Names f) : Names (fun ρ => Simulate.literal (f ρ)) :=
  iterate (F := Selection.key Simulate.Tag.step) (fun v => (value _).couple v)
    ((value _).couple base) a
end Names

end ReasonProblem.Describe
