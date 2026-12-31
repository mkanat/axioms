# When matching visible Masses leaves a tie

This is a follow-up. The dictionary results were known when we chose these
comparisons. On the 941 screened questions the same visible Mass at the same
signed offset gave a good match but tied 436 times. Breaking those ties with the
alternative central Masses of the [first test](../plan.md) worked on 256 of
them. On 452 constrained continuations the direct positions tied 256 times. The
target's own alternative sets scored 54.69% on those ties.

Check those two observations in other material, keeping the exact book tables
and rules. Use the [linked readings study's](../../../readings/reproduce.md)
archived test windows, primary draw 0 only. This study has already been used to
assess other rules. The comparison here concerns a new use of the existing book
tables, new central spellings relative to our dictionary test, and distinct
editorial labels. A shared link destination is an imperfect check on Meaning. It
can denote an entity, a concept, a page with several subjects or an editorial
convention.

## Which questions

The source supplies 1,566 groups of four English Wikipedia passages, each from a
different article, centered on a single identical spelling X linked to two
destinations, twice each. Each window has six positions before X and six after
it. Exclude every folded central spelling from the dictionary test. Require X
only once per window after case folding, four distinct folded windows, and at
least four alphabetic tokens in each one. This leaves 1,380 groups before
looking at their link assignments. Use each group once. Preserve the supplied
tokenization, including punctuation.

Save predictions for all three ways of placing two uses on each side. Keep the
first supplied use in the first position. Try the original order and both orders
obtained by moving the third or fourth use into second place, preserving the
order of the others. Rank these three layouts by SHA-256 of folded X and layout
index. Only at assessment, use the first layout in that order having one link to
each destination on each side. There are always two valid layouts. Make that
selection independently of any outcome or availability of continuation offers.

Keep the original title-screened book observations, eligible alternatives and
available cue IDs completely fixed. A word with no existing table row can still
give a literal match but supplies no inferred alternative. Measure how many
eligible new cue positions this excludes. Look separately at X absent from the
training books. Those books cannot contain a centered copy of such a window. For
this follow-up there is no general screen on repeated six-word strings. The
subset with unobserved X is especially informative.

## Comparisons

Keep the [original grading](../reproduce.md). In particular, a literal match
compares intersection over union of sets of visible folded alphabetic Masses,
optionally paired with their signed offsets. All ties split credit.

- **Main check.** When the signed literal rule ties, choose between the
  assignments by signed alternative sets. Compare with leaving those ties
  unresolved. Report both accuracy on the tied cases and the gain over the
  entire collection. Check the alternatives against matching literal words
  irrespective of position, and against rotating the alternative inventory by
  one exposure rank. A gain from resolving ties alone would not show that this
  particular evidence is necessary.
- **Continuation.** Use the same five-token left view and two distinct
  alphabetic offers as before. To give both direct and indirect comparisons
  access to both offers, require both offers among the recorded book rows and
  origins for the main continuation comparison. Also show all cases with offers.
  When the direct position comparison ties, use the target's own inferred
  alternatives. Compare with leaving the tie unresolved. Check own evidence
  against adding an inferred companion.
- **Direction.** The previous reflection moved the cues of both uses. Also
  reflect only one use in each pair, averaging the fractions for the two choices
  of which use to reflect. This preserves the displacement magnitudes. Compare
  this result with the signed rule and simultaneous reflection.
- Report the first two checks when X was absent from training. Also show the
  original dictionary material with the same calculations. The latter is
  exploratory. Do not pool the sources as independent replications.

Use the mean of paired differences per spelling with the same descriptive bounds
as before. For support for the main check, require the lower bound on the
overall gain above zero in the linked material. For a distinct advantage over
either alternative tie rule, require the corresponding paired bound above zero.
For continuation, make the same directional check on direct ties resolved by the
target's own alternatives. The other checks are diagnostics.
