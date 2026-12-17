import ReasonProblem.Diagrams.TruthTable

/-! The evaluated answers at the blank and at each of the six formula
constructors. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

variable {ρ δ x y : Obj U}

theorem absurdAt (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows) : ¬K.holds empty ρ δ :=
  fun h => denyBoth blankTwo (denyBoth blankTwo (denyBoth blankTwo
    (denyBoth blankTwo (denyBoth blankOne blankOne)))) ((trueAt K.blank i j).mp h)

theorem holdsSame (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows)
    (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.holds (K.two Ink.same x y) ρ δ ↔ K.val ρ x ≈ᵛ K.val ρ y := by
  apply (trueAt (twoIn _ l r) i j).trans
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    exact (K.valTerm (.param _) u).eq (K.valTerm (.param _) v)
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongOne (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem holdsBit (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows)
    (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.holds (K.two Ink.asks x y) ρ δ ↔ K.val ρ y ∈ᵛ pull δ x := by
  apply (trueAt (twoIn _ l r) i j).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    exact (K.valTerm (.param _) v).mem ((Term.param _).pull u)
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongOne (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem holdsBoth (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows)
    (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.holds (K.two Ink.both x y) ρ δ ↔ K.holds x ρ δ ∧ K.holds y ρ δ := by
  apply (trueAt (twoIn _ l r) i j).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    exact (K.holdsFormula u (.param _) (.param _)).and
      (K.holdsFormula v (.param _) (.param _))
  apply denyBoth (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply denyBoth (wrongOne (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem holdsArrow (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows)
    (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.holds (K.two Ink.arrow x y) ρ δ ↔ (K.holds x ρ δ → K.holds y ρ δ) := by
  apply (trueAt (twoIn _ l r) i j).trans
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo (joined l r) (by intro e; exact equalDepth e))
  apply omitRight
  · apply twoAt l r
    intro C a b u v
    exact (K.holdsFormula u (.param _) (.param _)).imp
      (K.holdsFormula v (.param _) (.param _))
  apply denyBoth (wrongOne (joined l r) (by intro e; exact equalDepth e))
  exact wrongOne (joined l r) (by intro e; exact equalDepth e)

theorem holdsEach (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows)
    (l : x ∈ᵛ K.signs) :
    K.holds (K.tag Ink.each x) ρ δ ↔ ∀ z, z ∈ᵛ K.signs → K.holds x (K.addN ρ z) δ := by
  apply (trueAt (tagged _ l) i j).trans
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitRight
  · apply oneAt l
    apply Says.forallAll
    exact ((Term.here _).mem (.param _)).imp
      (K.holdsFormula (Term.here _).old (K.bindTerm K.signs (.param _) (.here _)) (.param _))
  exact wrongOne l (by intro e; exact equalDepth e)

theorem holdsEvery (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows)
    (l : x ∈ᵛ K.signs) :
    K.holds (K.tag Ink.every x) ρ δ ↔ ∀ z, z ∈ᵛ power K.signs → K.holds x ρ (K.addP δ z) := by
  apply (trueAt (tagged _ l) i j).trans
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongTwo l (by intro e; exact equalDepth e))
  apply omitLeft (wrongOne l (by intro e; exact equalDepth e))
  apply oneAt l
  apply Says.forallAll
  exact ((Term.here _).mem (.param _)).imp (K.holdsFormula (Term.here _).old (.param _)
    (K.bindTerm (power K.signs) (.param _) (.here _)))

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
