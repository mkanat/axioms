# Are two positions telling us different things?

The [second challenge](../occupied/plan.md) showed that an entire supplied
predicate could be used by recognizing which positions it already occupied. When
it was omitted, the writer failed on every compact plural description and nearly
every past one. In [the paper](../../../../symbols.md) a Mass can have similar
Mobility to one other Mass in one respect and to another in a different respect.
Can two such observations help us choose the missing Mass? This is a new
experiment after seeing the first two panels, before running the analysis below
or inspecting the new authors' targets.

## Derive a small question from the connector table

Use the [previous training observations](../occupied/learn.py) at a name width
of two, the modal two intervening positions and modal final Mass. Take the two
most frequent occupants of the second position. As candidates for the first
position keep each Mass that occurs at least 100 times with **each** second
occupant. This cutoff was chosen after seeing training counts. It leaves four
choices here, `is`, `was`, `are` and `were`. The second choices are `a` and
`an`. These words motivate the experiment. The procedure gets the six actual
spellings from the training observations. There is no grammar label in the
writer and no expectation of exactly four similar words in a different language.

In each training article with both rows, find the first of these four Masses
after one to 24 words. Write F for that Mass. If the next Mass belongs to the
selected two, let B be that one. Otherwise B is empty. Call the rest of this
paragraph Z. Count one observation of `(F,B)` for the article. Keep a separate
version using only observations with exactly two words preceding F. Compare the
two short rows as in the [main experiment](../plan.md), but now compare
positions on either side of the possible connector as well.

## Construct two descriptions of Mobility

- For each F, what fraction of the observations have a nonempty B? Order the
  four possibilities by this fraction, splitting at the middle. This is a
  deliberately small experiment, with a two-by-two arrangement proposed in
  advance.
- Which members of opposite groups are also observed in the same paragraph?
  Count other candidate Masses one to 32 positions after F. Count each later
  Mass at most once per training article. Choose one of the two possible
  pairings across the groups by maximizing the total number of articles
  supporting the paired Masses in either order. Keep the opposite pairing as a
  control.

The first observation uses the immediately following position. The second uses a
set of more distant positions and answers a different question. Neither step
knows which words an English speaker would pair.

## Use new evidence to fill a position

Use the same visible descriptions D and two-position openings as before. For
each D, collect votes for `(F,B)` from these kinds of agreement.

- A common beginning of the short rows.
- A common ending of the short rows.
- A shared contiguous Collection anywhere in the short rows.
- A common beginning of D and the prose Z.
- A common beginning of all three rows, the two short rows and Z.

A Collection may be one through four Masses long. Keep the longest with at least
three observations. For the internal test count each occurrence and choose among
equal lengths by fewer distinct F values, then higher count, then earlier
position in the request. The other tests count one vote per article. With no
such evidence use the overall votes. Also evaluate each control on observations
with the same opening width.

Compare direct election from each ballot with taking one coordinate from the
prose and one from a short-row ballot. Choose the group whose members have more
votes in the prose alignments. Choose the pair whose members have more votes in
the short-row alignments. Use the unique F at the intersection. For B count the
prose ballot in the chosen group. Test the opposite pairing and exchanging which
row supplies which coordinate. The main new question is whether shared internal
positions in the short rows help when combined with the prose alignment,
compared with that prose alignment alone. Report the individual ballots,
including the modal control. The column for F has priority over B. Resolve ties
between equally supported positions by training frequency then the order of the
candidates in the initial table.

Test where the actual third Mass belongs to the four, and separately where the
initial two Masses are exactly the title or the supplied D immediately follows
`F B`. The first comparison is conditional on the author having used one of
those choices. It says nothing about deciding when one of those four is
appropriate. Report per-choice results. To check broader usefulness, take
**all** two-position requests and try a single change to the
[reciprocal](../methods.md) continuation. If its first proposed Mass belongs to
the four, replace that first Mass by the chosen F. Leave every other position
unchanged. Count exact next and six positions and both directions of change.

## New English forms

Two fresh authors wrote [one](../prompts/missing_one.tsv) and
[another](../prompts/missing_two.tsv) set of 32 compact descriptions with
targets and four pairs of deliberately ambiguous ones each. They know the
admissible English words. Each provides a two-word subject and a compact
description with cues for time and number, plus the complete intended sentence
using an intervening member of the four and optionally one of the other two. The
clear cases are balanced across the four intended combinations. For each
ambiguous pair the input is identical and the full target differs. Even a
perfect deterministic writer could satisfy at most one target in a pair. Keep
these rows separate. Use a separate scorer to count exact F and exact inserted
words. This measures recovery of an author's decision from constructed cues,
with no guarantee that their chosen answer was unique.
