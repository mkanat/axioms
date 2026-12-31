# Can the system discover its own units?

This follow-up asks how much of our result depends on already having a word
division. We know the earlier results on these same folios, including the large
difference between spelling and whole-line construction. Use the repository's
training engines directly and keep their published settings.

- Use [wordspaces](../../wordspaces/README.md) with its smaller-corpus (Books)
  settings, all 15 rules, four recounts, joined-line and shuffled controls.
  Delete spaces in **training and test** after the engine's projection to ASCII
  letters. Compare the proposed cuts with each reading of uncertain spaces.
  Compare whole words, cut positions, exact entire lines, novel spellings and
  units nowhere in the unspaced training text. A recovered cut agrees with a
  transcription choice. Its status in the underlying script is a separate
  question.
- Check that the split and joined readings give identical letter streams, hence
  identical inferred boundaries. For the main reading count the cuts retained at
  agreed gaps, uncertain gaps and within words. Compare the placements on lines
  free of the marked uncertainties.
- Ask the engine to continue one truncated unspaced prefix per eligible row.
  Keep its own choice of where to stop and its controls. Compare to continuing
  from supplied spaces. This is a different task from taking five words and
  predicting the next word or End.
- Use [mass](../../mass/README.md) directly with the original minimum of ten
  examples and exact whole-word neighbors. Check form assignments, unobserved
  alternatives and completion of partial words. This compares to the earlier
  exploratory test of edits with projected sign neighbors, which uses a
  different population.
- After removing test spaces, use the inferred training divisions to answer the
  two-way order question about the **original** test Masses. Fix the population
  by the original training divisions, irrespective of the competing rule. Also
  compare the same ordering rule with all boundaries shifted by one letter
  within each row. This checks whether the choice of origin matters.

The letter stream, complete test lines, truncated prompts and scoring labels
must remain separate. No tuning on held-out gaps, including selection among
recount depths. Retain both quire checks. Only the transcripts enter the
engines.
