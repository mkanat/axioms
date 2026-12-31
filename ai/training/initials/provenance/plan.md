# Had the writer ever seen the long form?

This is a diagnostic of the [frozen writer](../plan.md). Its test run has
started in the parent experiment. We have examined development results on actual
labels and are still counting the development proposals. Fix these checks before
reading any test results here. Reuse the same training articles, prompts,
outputs and paragraph numbers. Never give a training lookup from this study to
the writer.

## Two ways to locate the earlier Collection

- **Start with the answer.** Take every instance of a Mass w made of two to
  seven ASCII capitals followed by a close immediately after the opening
  parenthesis. Use the parent study's backward matches to infer a possible long
  form L. Keep all positions from the first match through the word before the
  mark, including skipped positions. Count failures to find L separately.
- **Start with the proposal.** Include every occasion on which Revised or its
  more restrictive version Prefer elected to write new letters, including ties
  in output with Literal. Use the bit string from the writer's own column to
  identify L. Keep ordinary text, numerical continuations and every other
  failure. These positions are available before seeing the answer. The two
  definitions of L can differ even for a correct spelling.

Compare the first two positions as one Collection, and separately the first
token alone. For actual answers also check the task where the form is supplied.
Use the original rules throughout. A guess that fails to produce a spelling
earns zero. The restrictions on actual labels favor the construction task. Keep
[the unrestricted results](../README.md) alongside these diagnostics.

## Training evidence

Count w, L, `L (` and `L ( w )` as uninterrupted token sequences anywhere in one
training paragraph. Use all four article indices for folded spellings and scan
the original text separately for literal case. Include overlapping occurrences.
Titles and metadata are outside the search.

Partition aligned labels by the first absence in the progression L, `L (`,
`L ( w )`. Separate cases where both w and L are absent from the whole training
text after folding case. Also count forms present only after folding, and divide
full repeats by one, two to nine and at least ten occurrences. For targets
lacking L, check the first occurrence per distinct folded (L, w), and the
[existing overlap screen](../novel.py). For jointly absent targets also check
that w had no earlier appearance on its own page.

## Comparisons

For actual labels with L absent, compare the revised letter positions with the
simple ones used on exactly the same openings and with the consecutive capital
rule that can jump over marked words. Include Prefer and Literal and show gains,
losses and page counts. Repeat on jointly absent labels. Development suggested
gains on the first group and a tie against jumping over marked words on the
second. Treat the rest as diagnostic breakdowns.

For all projected openings count the exact successes and their fraction of
proposals, including when **both** projected forms were absent. Compare Prefer
and Revised on their respective choices, with Literal, skipping and simple
positions scored on each of those same opportunities. A method can have higher
precision and produce fewer right answers. Report both. Also count when the
spelling and the extent of L agree with the retrospective alignment. A match
does not prove that the short spelling refers to that concept.

Verify all saved locations against the original training articles. Recount every
queried `L (` and `L ( w )` from the parent's scan of openings and compare the
uppercase counts with the independent background inventory.
