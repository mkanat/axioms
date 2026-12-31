# A movement within a movement

This is a new study after seeing the first two panels and the six pairs of
controlled conditions. We explored several possible ways of comparing positions
around a moved Mass, intervals within openings, and how to choose among
different interpretations of a joined word. The exploratory results informed the
procedures in [interior.py](interior.py). We now fix those procedures for fresh
requests before inspecting their answers.

- Search the remaining component leaders for statements with one of the learned
  intervening Masses, a mover, a gap, another mover and a nonempty tail.
  Separate first words already seen moving past two different Masses and those
  without that evidence. Take 80 each. Compare forcing the second movement
  (`inside`) with the existing spelling check, and with always moving the first
  or last available word. Does that distinction depend on the familiarity of the
  first word? In `limited` change the movement only for an unfamiliar first
  word, as in the original search for these Masses.
- From other statements take 160 with an initial joined word. Compare the
  earlier changes, requiring matching final letters and using pooled support
  (`pooled`), and also preferring witnessed following words (`letters`).
- Take 160 questions with a known mover other than the usual simple addition and
  no previous standalone exchange with two movers by the next word. Compare the
  previous position of return with evidence immediately after movers (`right`),
  also aligning the first and last word of the candidate Collection (`edges`),
  and allowing a movement within it (`inside`).
- Take a separate 48 controlled pairs from two more writers. In one member, a
  relative clause is inside the opening. In the other, the clause appears after
  the main movement. For each learned sign, compare both directions. Require
  both opposing forms in a pair as well as counting members separately.

Use the original blind writing instructions and exact agreement criterion on the
first three sets. Select in the same order by ID hash, excluding both previous
panels. Report scores in each stratum separately. Neither the proportions in
these strata nor the controlled examples estimate general English frequency.
