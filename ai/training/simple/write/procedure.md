# How the writers decide

Read the [original question](design.md), [subsequent controls](second.md),
[ordering of comparisons](calibration.md) and
[specific interventions](interventions.md) for the history. These are
applications of [Similarity from Symbols](../../../symbols.md). The paper gives
the ideas of Mass, Collections, alignment, Position, Mobility, direction,
changing origin and counting evidence by column. All limits, tie rules, ways of
combining votes and uses of paired text below are study choices.

## What counts as a question?

The two [introductions](../../corpus/simple/plan.md) are each a single unit.
Keep punctuation and case-fold the spellings. The writer has a complete ordinary
paragraph `A` and a visible prefix `P` of a Simple paragraph on the same
subject. It can answer with a Mass, End or a pass. End means the end of this
paragraph, even if there are more paragraphs in the article. A period is just a
Mass. A pass is always a miss.

Each ordinary account begins a new series of questions. The first gives no
Simple words at all. Then reveal one more actual Simple Mass per question. The
final one tests End. No length or other indicator of whether the article is over
accompanies the question. Within one reply, the writer can only extend the
visible prefix with its own choices. A new question always starts from the
author's text. The writer cannot revise an answer after seeing more text.

Training uses just the two paragraphs side by side. Subjects being the same
offers some prior evidence about Meaning. Nobody tells the writer how much of
the content is shared, what a title is, what counts as a grammatical class, or
that the second register might be simpler. A title that occurs within a
paragraph is visible there. The training rows are ordered, but the writer never
sees page numbers as text.

## Establishing the origin

Use zero-based positions, with Start before the first word and End after the
last. At the outset `a = b = 0`. On seeing the next word of `P` of length `n`,
find the longest uninterrupted ending of `P` also ending somewhere in `A`.
Suppose that match ends immediately before position `j` in `A`. Break ties in
this order.

1. Prefer `j` closest to `a + n − b` using the previous origin.
2. Prefer `j` closest to `n`.
3. Prefer smaller `j`.

Store `a = j`, `b = n` and the width `w` of the match. If there is no match,
keep the old three values. The **current** width is zero while `b < n`. An exact
opening has `a = b = w = n`, including Start.

This same procedure is applied to every position in the training pairs. An extra
state marks Start, an exact opening, or one of seven possible distances
`min(6, n − b)` since agreement. The distance distinguishes a current agreement
away from an exact opening from a place where we have just lost the alignment.
No summary of later words of the Simple account enters this state.

## Three comparisons that need no paired observations

- **copy** starts at `a + n − b` in `A` and continues there for the entire
  reply. At or beyond the end of `A`, give End.
- **target** looks at every Simple training position, including the opening and
  final boundary of each paragraph. Align them on the longest continuous ending
  of `P`, going left as far as and including Start. A one-word match plus Start
  is a width of two. If there is no matching position, pass. Otherwise the most
  frequent actual next Mass among the surviving positions wins, including End.
  Break ties by the earliest training row and then the earliest contributing
  position. Reconsider after each word.
- **base** compares the two kinds of alignment after each word, without
  reference to which training paragraphs were paired. The selected rule
  (`license_near`) copies on an exact opening. Also copy on a current source
  agreement if its width is at most one short of the target width or greater,
  **or** if _any_ of the surviving Simple training positions offers that same
  next Mass. Otherwise use target, falling back to copying on a pass.

Other unpaired rules are retained. `active` always copies on a current
agreement. `near`, `longer` and `equal` ask whether the current positive source
width plus one, the width itself or the width minus one respectively reaches the
target width. `stable` copies on a current agreement of two or more, or a single
agreement if target width is at most one. `licensed` restricts the decision to
whether a current copy proposal appears among the surviving target ballots.
`license` drops the automatic preference for an exact opening. `license_long`
and `license_stable` also accept the named width rule. `absolute` uses `A[n]`
and `stay` uses `A[a]`.

## Reading paired observations

Each candidate observation is an opening of a Simple training paragraph together
with its ordinary partner and current origin. Require its extra state to agree
with that of the question. Line up the two accounts on their current origins and
compare these columns, nearest first.

| Order          | 1       | 2       | 3        | 4        | 5        | 6        |
| -------------- | ------- | ------- | -------- | -------- | -------- | -------- |
| Simple first   | `P[−1]` | `A[a]`  | `P[−2]`  | `A[a+1]` | `P[−3]`  | `A[a+2]` |
| Ordinary first | `A[a]`  | `P[−1]` | `A[a+1]` | `P[−2]`  | `A[a+2]` | `P[−3]`  |

Negative indices count from the end of the visible prefix. Use up to eight
positions on each side, repeating Start and End beyond the boundaries. For each
order keep the longest sequence of agreeing columns with at least three distinct
training pages. Require at least two columns so there is a position from each
register. The final ballots count **positions**. Several may come from the same
article.

The next Simple position of each **training** observation casts one vote.

1. Vote End if it ends the account.
2. Vote `+0` if the next Mass is also at that observation's ordinary position
   `a`.
3. Otherwise, when the next two positions agree with the ordinary account at
   displacement `+k`, vote for that displacement. Use the first agreement for
   `k` from 1 through 64. End is available as the second position.
4. With no such match, vote the actual next Mass.

There must be **more** votes for one instruction than for all the others
together. A vote for `+k` is then interpreted in the **question's** ordinary
account. A position exactly at End gives End. A position beyond End is invalid.
A literal vote travels unchanged.

**paired** uses the selected `concur` rule. Each order must yield a valid
majority and the two instructions must give the same actual answer in the new
text. Otherwise use base. The two pools often overlap or are identical.
Agreement is a restriction on when to use an answer, with no assumption of
independent evidence.

### An example with invented words

Say that the following observations remained just after seeing `A` as the
visible first word.

| Ordinary account      | Simple account | Actual next Mass | Movement |
| --------------------- | -------------- | ---------------- | -------- |
| A (red) east.         | A east.        | east             | +3       |
| A (blue) west.        | A west.        | west             | +3       |
| A (purple) up.        | A up.          | up               | +3       |
| A (silver blue) west. | A west.        | west             | +4       |

With `A (other) north.` in view, the actual-word plurality is `west`. The
earliest vote for `+3` came from `east`. The new Mass at `+3` is `north`. Both
orders agree on that answer in [the executable example](test.cpp). Change the
length of the material in parentheses and the fixed displacement can fail. The
separate [two-edge test](checks/) locates an endpoint by observing the Masses at
the two ends of the interval.

## Controls on voting

These decisions use the Simple-first order unless specified. Failure to find a
usable proposal returns control to base.

| Rule                     | Change to the calculation                                                                                                          |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| `first`                  | Use the most frequent instruction at the longest agreement with even one training page.                                            |
| `three`                  | Keep plurality but require three training pages for the alignment.                                                                 |
| `vote`                   | Require a strict majority on the three-page alignment.                                                                             |
| `reverse`                | Use vote with the ordinary-first order.                                                                                            |
| `literal`                | When vote finds a majority, take the most frequent actual next Mass from all those aligned observations.                           |
| `donor`                  | When vote finds a majority, use the earliest actual Mass among observations contributing to that majority.                         |
| `unanimous`              | Require unanimous support for the instruction.                                                                                     |
| `once`                   | Fall back from a missing majority to first.                                                                                        |
| `literal_major`          | Require a strict majority of actual next Masses, counted without displacement marks.                                               |
| `merge`                  | Merge the votes by the actual answer after projecting displacements to this article. Include invalid positions in the denominator. |
| `hybrid`, `hybrid_merge` | Try vote or merge respectively, then literal_major.                                                                                |
| `retreat`                | Drop one column at a time until finding a majority. Retain the two-column minimum.                                                 |
| `either`                 | Use vote, then reverse if needed.                                                                                                  |
| `widest`                 | Prefer the valid majority with more matching columns. Resolve ties with vote.                                                      |
| `direct`                 | If vote has no usable answer and the last supplied Mass has no source alignment, use first.                                        |

The [paired handover controls](interventions.md) change just what is emitted at
an accepted decision. `only1`, `only2`, `only3` allow respectively one, two or
three initial decisions under paired and then revert to base. `finish_source`
gives the same first answer, updates the origin once, and continues copying from
there. `finish_train` gives the same first answer, then continues after the
first position in the earliest winning observation under vote, whether or not
the first words actually agree. Without that majority it tries the earliest
winning observation under target. With no donor word to follow, it passes.

## Where can an interval end?

At each current agreement other than Start, consider ordinary intervals `[a,d)`
of widths 2 through 64 with at least one real word remaining at `d`. For each
spelling of the right edge `A[d−1]` keep its first such interval. Observe the
left edge `A[a]` and that right edge. Training support means that the following
Simple Mass differs from `A[a]` **and** the next two Simple positions agree
starting at `d`. End can fill the second position.

`edges` requires three supporting articles, a strict majority including negative
opportunities, and at least two supported widths. Count only the first
opportunity per key and article in training. Prefer the key with more successes,
fewer opportunities, then earlier `d`. `fixed` uses the most frequent width for
that same evidence, with ties to first observation. `early` and `late` shift the
proposed landing by one. `head` uses the most common successful width at the
left edge alone. `always` drops the majority requirement, `constant` drops the
width variation requirement.

Also try extending the two-edge key with the word just before the interval, the
next word inside a width of at least three, the word just after it, or both the
additional inside and following positions. Prefer the more specific key, then
the same evidence ordering as above. `more` keeps variation and a majority,
`any` keeps a majority, `high` asks for at least two thirds. `marked` and
`revert` use the proposals under more, or their modal widths, before direct.
`strict` uses high before vote. The [independent width study](checks/) covers
controls on both positions and separate sensitivity checks.

## Exchanges

An [observed exchange](../mobility/plan.md) of `X` with `Y` may locate a source
position after an apparent rewrite. Look for a visible ending of the Simple
prompt matching the beginning of `Y` and immediately preceded by at least one
Mass in agreement with the left side of `X` in the source. Start also counts.
Continue `Y` if unfinished, otherwise resume in the source after `X`. Prefer the
greatest total width of the left agreement and visible part of `Y`, then more
visible words of `Y`, more supporting pages, earlier round, earlier source
position and finally the original order in the table. `lex1` through `lex3`
allow exchanges through the indicated round. `lex_missing` requires a stale
alignment, `lex_mutual` requires each member to have strictly greater initial
support for the other than for any remaining partner, and `lex_strict` asks for
both. `extended` and `renewed` try lex3, then respectively more or any, then
direct.

Separately check
[changes supported at the ordinary opening](../mobility/questions.md). Use each
unique occurrence of `X` where `Y` is absent in the ordinary paragraph. Keep
proposals with more aligned training pages using only `Y` than using only `X`,
then require a majority over all outcomes with at least one, two or three
supporting pages. Ask for the next turn just before a change at the current
origin, partway through `Y`, or just after `Y`. Prefer greater total width as
above, then more visible `Y`, deeper agreement in the ordinary context, more
supporters, fewer pages tried and an earlier source occurrence. The
[single-position check](exchange.py) leaves all ordinary writer outputs in
place. The selection uses only information available at the visible prefix.

## Counting successes

Keep Start in its own table. `all` means nonempty prefixes, including the final
position of the paragraph for measures that count End.

- `next` includes End. `next_real` excludes End.
- `two`, `three` and `six` require at least that many real words remaining, with
  punctuation counting as words. `letters` is the subset of six where every Mass
  consists entirely of letters.
- `through` requires either six exact words or all remaining words and the
  correct earlier End. Exactly six words do not require a seventh decision.
- `short` covers the six openings nearest End when available, including End
  itself. `end` asks only about immediate End.

A gain is a correct answer where the comparison was wrong. A loss is the
reverse. Failures to agree with this particular author count even if a different
answer is equally reasonable. If article `i` contributes `nᵢ` opportunities and
a net gain `dᵢ`, the reported change `p` is the sum of the net gains divided by
the total opportunities. `cluster_se` is the square root of the sum of
`(dᵢ − p nᵢ)²` times `N/(N−1)`, divided by the total opportunities, where `N`
counts the articles. Report in percentage points. A zero in this column when
`N < 2` in the dense tables means unavailable. The per-article average gives
each eligible page the same weight. Related templates can still make pages
dependent. Effects on several openings in one paragraph can arise from a single
correct or incorrect decision.

A six is **new** only if its entire uninterrupted spelling is absent from both
training registers, the supplied ordinary text and the supplied Simple prefix.
`clear` excludes introductions sharing a run of 16 with either training
register, using the whole introduction when shorter. This screen checks both
accounts. `whole_source` means that the whole Simple account occurs in the
supplied ordinary account. All such checks take place after generation. The
six-word overcopy count measures using an uninterrupted source six when the
author's six does not occur there. Undercopy is the converse, including a writer
who stopped too early. Two different source runs are counted as both copying
even if they disagree.

The longer free trial asks for up to 36 words at Start and after four or eight
visible words. Stop at the first End or pass. With 36 real words, record the
limit, even if the author also had exactly 36 left. An on-time End can have the
wrong words in front of it. Record exact replies through End separately. A
repetition is a repeated six within the continuation, possibly overlapping. A
triple is an immediate threefold recurrence of a Collection one through six
words wide. Both screens are also applied to the author's remaining text capped
at 36 words. For a free reply with at least six words, `new6` in the free table
tests the **entire emitted reply**.
