# Reading an invented Mass after an opening parenthesis

## Question

A writer can propose a Mass that never occurred in training, compressing the
visible positions of several words into letters. Does the result name a coherent
Collection? Is writing that name here plausible? Does the reader choose the same
first position for the Collection as the writer used? These are separate tests
of the [paper's](../../../symbols.md) ideas and of the
[specific writing rules](../write.py). Readers supply no inputs to training,
writing or selection.

We fixed this protocol after a development pilot on 40 of 695 eligible articles
and before drawing or examining this panel on the test split. The
[pilot](dev.tsv) had 170 distinct displays, two agent readings apiece. The two
readers assigned the same grade to 164 displays and the same first position to
122 of 125 uppercase pairs, including agreements on zero. Both accepted 28 uses
of Prefer, 12 of Literal, 24 of Skip, 27 of Equal, none of Reverse and 37 of the
author's pairs. Only five of Prefer's pairs matched the author's tokens. Retain
the same [rubric](reader.md) and use new sessions for the test.

## Draw and controls

Take every opening where the two-position writer chose to construct a short form
(`pair.#prefer` equal to 1) whose spelling is absent even after case folding
across the training text. The [selector](packet.py) retains a single position
per article, taking the lowest SHA-256 of `visible/{page}/{row}/{column}`.
Neither the actual continuation nor any rating influences selection. Count every
selected page, including readers' ties and unusable openings. Preserve case,
punctuation and the same visible positions for all six continuations.

- **Prefer** writes the proposed uppercase Mass and a closing parenthesis.
- **Literal** writes two positions from the strongest literal comparison used by
  the writer, including its fallback.
- **Skip** takes the consecutive capitals while jumping over the learned
  omissions and writes the resulting short form plus a close. An unavailable
  form yields Literal.
- **Equal** uses the original pattern of uppercase, lowercase and other initials
  without marking learned omissions. It has the same fallback.
- **Reverse** reverses the proposed letters, preserving their identity, number
  and case. This is a deliberately conspicuous order control.
- **Author** supplies the first two actual positions. End of paragraph can be
  one of the positions.

Skip, Equal and Reverse operate at the writer's same decision to try a short
form. The set favors construction over Literal when later comparing the
incidence of short forms. It can still contain any actual continuation. Preserve
identical outcomes across writers.

## Reading

Assign each distinct pair of displayed strings to two fresh AI agent sessions,
using 48 sessions in each of two separately ordered assignments. A reader sees a
single proposal per distinct visible opening, even where that opening recurs in
different articles. Group and order by separate digests salted by assignment and
session. Use local consecutive row numbers. Each reader sees the
[same instructions](reader.md), up to twelve preceding tokens, the opening
parenthesis and two proposed positions. Mark positions with indices on the left
only. Keep apostrophes as written. Supply no article identifier, method,
intended expansion, selection condition or other continuation for that opening.
The readers can still recognize an invented abbreviation, and can share errors
because they use the same underlying model.

## Scoring

Count an acceptance only if both readers chose A. Compare Prefer with every
other rule on these same openings, retaining both the gains and the losses.
Count names separately where both select the same positive first position. Also
show the intersection, where both accept the proposal and select that position,
and whether the readers' choice agrees with Prefer's actual spelling rule. The
writer uses the start of its learned pattern. Reversing the new spelling through
repeated possible letters could infer a different start. Keep each underlying
vote by packet, row and digest of the displayed text. The [program](rate.py)
checks the complete assignments and votes when replaying the scores.

Report the same comparisons on nonrepeated source rows from the overlap screen,
one sample per distinct hint, hints with the entire paragraph so far visible,
and the following groups defined **after writing**. Separate actual uppercase
forms followed by a close from all other continuations, exact responses by
Prefer from its misses, and the cases where none of the five proposals matched.
This last group can include an alternative that reads naturally. The tests
establish local readings of two positions. Neither a local reading nor a
plausible referent establishes an official abbreviation, a correct fact, or the
intended next thought. Compare those judgments with actual reference matches.
