import EuclideanProofs
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ScaleneSpace.External

run_cmd do
  let roots := [``Diamond.paper_ranking, ``Diamond.exact_dimensions, ``span_eq_affineSpan,
    ``ruler_fixes_shape, ``ruler_dimension, ``square_fixes_shape, ``square_dimension, ``created_square,
    ``axes_initial, ``axis_midpoint, ``axis_extension, ``axes_preserve]
  for root in roots do
    for axiomName in ← Lean.collectAxioms root do
      unless [``propext, ``Classical.choice, ``Quot.sound].contains axiomName do
        throwError "{root} depends on unexpected axiom {axiomName}"
  logInfo m!"Checked {roots.length} external results against the standard Lean foundations."
