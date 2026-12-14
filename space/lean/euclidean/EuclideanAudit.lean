import EuclideanProofs
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ScaleneSpace.External
open ScaleneSpace

-- A candidate realization supplies only distinct positions and agreement on
-- observed outcomes. The shape theorems must supply their own realization.
example {S : Stage P} [Dist X] (f : P → X) (distinct : Function.Injective f)
    (agrees : ∀ i j : Item S.toSides, External.cmp (measure f i) (measure f j) = S.ranks.read i j) :
    Realizes S f := ⟨distinct,agrees⟩

example {R : Ruler} (built : Constructed R) : FixesShape R.stage (coordinate R) :=
  ruler_fixes_shape built

example {S : Stage Five} (choices : CrossChoices S namedFive) : FixesShape S square :=
  square_fixes_shape choices

run_cmd do
  let roots := [``Diamond.paper_ranking, ``Diamond.exact_dimensions, ``span_eq_affineSpan,
    ``ruler_fixes_shape, ``ruler_dimension, ``square_fixes_shape, ``square_dimension, ``created_square,
    ``axes_initial, ``axis_midpoint, ``axis_extension, ``axes_preserve]
  for root in roots do
    for axiomName in ← Lean.collectAxioms root do
      unless [``propext, ``Classical.choice, ``Quot.sound].contains axiomName do
        throwError "{root} depends on unexpected axiom {axiomName}"
  logInfo m!"Checked {roots.length} external results against the standard Lean foundations."
