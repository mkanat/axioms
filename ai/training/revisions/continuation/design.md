# Can we continue a revision?

Give the writer an earlier text and just the first part of the current text. Ask
for the next Mass, for the next six positions, and for a longer continuation
using its own words. This is a **conditional** task. The old text can already
contain the entire answer. This is useful for testing a particular proposal in
[Similarity from Symbols](../../../symbols.md#alignment-of-collections). When a
Collection admits different occupants, can we learn where its missing right edge
is likely to be?

Suppose two observations in training are

```text
    the road crosses the valley near oak hill .
    the road crosses the upper valley near oak hill .
```

Now give the writer an earlier paragraph containing
`the road crosses the valley near pine ridge .` and a new opening
`the road crosses the upper`. One observed way to end the new interval is to put
the next word at the **first** old position after `the`. That supplies
`valley near pine ridge .` for these particular Masses. Replacing one old word
by one new word would instead start at `near`. No cue identifies `upper` as
something inserted. The same question applies when an entire phrase has changed.
This is a constructed illustration.

## Evidence at the cut

Use the [paired first paragraphs](../../corpus/revisions/README.md) for **all**
pages with an opening on both sides, including identical leads and completely
different ones. Older and newer mean the two exports. Extraction, source dates
and the choice of first paragraph can differ even without a textual edit.
"Change" below always concerns the supplied streams. Identifying an edit by a
particular person would require further evidence.

- A page enters one split by its immutable ID. Neither this ID nor metadata,
  revision date, display title, similarity of whole paragraphs, link spans,
  length of the new paragraph or a marker for any edit is available to a writer.
  The order of tokenized first paragraphs is fixed. The two case-folded versions
  share one spelling inventory, with punctuation retained. An unseen spelling
  has no training positions. It can still equal the same spelling on another
  visible side of the question.
- Every nonempty prefix of the newer paragraph gets a decision, including the
  prefix immediately before End. This is a fresh comparison given the author's
  visible prefix each time. Writing a longer answer is a separate task with
  feedback. The earlier paragraph is always visible in full.
- An exact **next** answer includes an immediate End. An exact **six** needs six
  real positions still to come. A through-End comparison also counts shorter
  targets and requires the End at its exact position. Abstention and immediate
  End differ. A zero in an issued reply marks End, with zero padding. Six copies
  of 4,294,967,295 mark an abstention.
- The main denominator includes all opportunities as defined above. Also report
  all cuts where a difference is already visible, including the **first** such
  cut per page. This selection uses nothing after the cut. A difference is
  visible as soon as the new prefix differs from the equally long beginning of
  the old paragraph, or extends beyond the old End. Scores on changed paragraphs
  or previously unseen continuations use additional outcome information and are
  diagnostics only.

## Two ways of placing the visible prefix in the older text

First take the longest continuous ending of the new prefix that occurs in the
old paragraph. Compare all occurrences at that width. Try the earliest, the
latest, and the **nearest** to the new cut in distance from Start. Take the
earlier of two equally near occurrences. Read forward to propose a reply. If the
last Mass has no occurrence, these comparisons abstain. Other controls include
copying at the same absolute position and aligning on the longest ending in
_any_ current training lead, without giving the writer its own older text. For
the latter use all occurrences at that width. Choose the most frequent entire
reply or choose a column at a time, retaining only donors agreeing so far. In
both cases the earliest supporting position breaks a tie.

Separately align old and new positions in their original order by identical
Masses. Keep the most aligned positions, then the most aligned adjacent pairs,
including a shared Start preceding the first real position. Resolve remaining
ties by the latest matched current position, then the smallest absolute change
of position there, then the earlier old position. If only interior choices
differ retain the first found by [the scan](position.hpp). The same comparison
can run through an arbitrarily long paragraph. Every extension has one of two
forms. It can follow an earlier alignment, or earn an extra adjacent pair by
extending the positions immediately before this pair on both sides. Keeping
these two possibilities at each agreement gives the optimum without examining
any hidden words. [Independent tests](test_positions.py) can enumerate every
ordered choice on short examples.

Let `a` and `b` be counts through the last aligned old and new positions, both
zero if only Start matches. Write `g` for how many new Masses have been shown
since `b`. Reading forward at `a` treats that material as an insertion. Reading
at `a + g`, capped at End, treats it as an equal-width replacement. The current
text alone cannot determine which is appropriate.

## Learning from other pages

At each cut of every paired **training** lead, record that same alignment. Keep
separate observations for exact prefixes, for prefixes with a change and a
regained alignment (`g = 0`), for each `g` from one through six and for longer
gaps together. A donor for a new question must agree on this observed state.
Align on the last current Mass and on the **next old** Mass from `a` or its End.
Keep matching positions in order

```text
    current −1, old +1, current −2, old +2, ... , current −6, old +6
```

where current −1 is the last visible Mass and old +1 is the first Mass after the
old origin. Stop at the first disagreement, or earlier to retain a minimum
number of supporting pages. A matched Start or End on one side ends the search
on that side. The two support conditions are a single training occurrence and
three distinct training pages. The order of comparison, width limits and tie
rules are experimental choices. Retaining signed positions, comparing
Collections and changing origins follow the paper.

Each retained occurrence casts one vote. A literal vote gives that donor's
actual next six, stopping at any earlier End. To make a positional vote, find
the earliest point in this reply where the rest of the reply agrees exactly with
the donor's own older text. Compare old starting offsets 0 through 12 after `a`.
Require at least two matching positions counting a joint End, except that a
shared immediate End also qualifies. A coincident End alone after two different
continuations does not qualify. Prefer the offset nearest `g + j` for a return
after `j` extra words, then the smaller offset. Use seven for longer gaps here.
Keep the extra words literal and replace the agreeing part by its **old
positions**. A through-End agreement continues to vote for successive old
positions through the horizon, allowing a longer recipient. Without agreement
keep the literal vote. For example, an insertion might give
`[of, the, @0, @1, @2, @3]`, where `@0` means the first old Mass after `a`.

Count identical proposals as wholes or by successive columns. Spell out the
positions **in the old text of the question** only after the vote. A position at
or beyond its End gives End. Separate controls keep literal votes, transfer only
after choosing a literal winner, write the selected donor without transfer,
shift the return, force a zero or equal-width displacement, and rotate the old
tails amongst the very same retained voters. Rotation is by one in source order
and preserves all literal votes and the matched columns. A single voter cannot
change under this control.

## When a proposal earns a place

The main comparison concerns openings where the latest visible Mass has **no
occurrence in the old paragraph**. An uninterrupted ending has run out of
evidence there. The simple fallback reads the nearest occurrence of the longest
old ending elsewhere. With no such ending it takes the current training vote,
and if that also abstains it holds the old origin. Test substituting the paired
positional vote, when available for gaps of one to six, on those missing-Mass
openings alone. Keep the same fallback everywhere else. Compare a whole vote for
six positions and a column vote for the next position, with the corresponding
fallback. Track the effect of switching on all opportunities, all visible
changes, the eligible openings, the first eligible opening per page and distinct
positions of proposed returns.

Also test whether any continuous **join** between a current training lead and
the older text suffices. At each old offset 0 through 12 after `a` consider up
to six old Masses preceded by up to six visible Masses, with at least one
position on either side. Search for an exact occurrence of the complete join in
the current training leads. Compare total width, smaller side width, number of
occurrences, proximity to `g`, then earlier offset. If there is evidence resume
at the winning old position. Otherwise keep the simple fallback.

We also try broader applications including one when the visible text has
regained an old position and a second change in the future can be anticipated. A
separate comparison asks if an earlier changed interval within this same lead
should be copied to a later occurrence. It often should not. See the
[frozen comparison](plan.md) for the final choices and which results address the
primary questions.

## An indirect use of a changed interval

On **training pages** observe `X` in the earlier lead, `Y` in its newer version,
with the same two Masses immediately to the left and two immediately to the
right. Both are one to three Masses long and share no Mass. The closest position
on each side must be an actual Mass, the next can be Start or End. Use the
ordered alignment through `Y`, with `Y` exactly the new span since the aligned
origin. Keep an observation only if those two right neighbors identify one old
width unambiguously among one to three positions.

On a new page the writer knows the new `Y`, the left positions and the old text,
including _possible_ right neighbors. It does not know that the new interval has
ended. For each proposed old width, ask if the corresponding `X` and `Y` have
ever occupied this relation. If there is no direct observation in either order
at **any** candidate width, ask if `X` has exchanged with `Z` and `Z` with `Y`
on distinct training pages. Count distinct `Z` for each width. Check four
distinct training pages, direction of the changes, presence or absence of the
same edge Masses in those observations, and support from each side alone without
requiring a shared `Z`. Try requiring the neighbors to agree in the _same_
signed positions, in reflected positions, or anywhere. Count both predicting
whether to resume and **where** to resume. Compare proposals to consuming one
old word, equal widths, and the best uninterrupted and paired alternatives. A
shared neighbor may explain the result. Changing the same interval is evidence
of Mobility. Equivalence of Meaning would require an independent check.

## Development history

An early rehearsal partitioned only development pairs by page ID ending in zero,
reserving 6,192 pages for questions and using the other 56,521 for training. On
this rehearsal the nearest longest old ending was stronger overall than always
following the last ordered alignment. At the 6,957 eligible openings defined by
a missing Mass, a one-to-six-position gap, paired evidence and six real tokens
ahead, writing from the current training leads alone got 197, holding the last
old origin got 228 and the paired positional vote got 903. Transferring earlier
changes wherever they recurred lost heavily. Indirect links were often dominated
by punctuation and other frequent Masses. These observations motivated the
controls above. Rehearsal and development outcomes are exploratory.
