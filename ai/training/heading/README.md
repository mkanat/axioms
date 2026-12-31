# Writing a whole short paragraph

On 63,625 held-out Wikipedia articles, two visible pieces of an article together
recovered **24,477 of 124,207** complete short paragraphs (19.71%). The
preceding short paragraph alone recovered 15,596. The article opening alone
recovered 16,567.

A useful distinction emerged when we let the writer reconsider its answer. It
helped to read a few words the author had written after a missing heading.
Feeding the writer its own proposed words made the answer worse.
[Read the experiment in both directions.](reading.md)

## An example of the combined positions

In the [Lower Gangetic Plains article](https://en.wikipedia.org/?curid=4118832)
on development, the previous line was **Geography**. Among 78,264 training
examples where a further pair followed Geography, the most common next line was
**Demographics**, with 17,617 observations. Using the lead alone proposed
**Fauna**. Now keep Geography and require the two-word Collection
`forests ecoregion` in the lead. There were 40 continuations, including 26 with
**Climate**.

Move the origin again. Of 95 training pages where Climate was a heading and the
lead contained the same Collection, 12 began their long paragraph with the first
lead token followed by `climate of`. The result here was

> Climate
>
> The climate of …

Both parts matched the source. A further step proposed **Flora**. The author's
next qualifying line was **Fauna**.

This is one selected example. The writer saw the lead and previous heading, with
no candidate choices, title or words after the cut.

## What counts as a paragraph here

We used the full [English Wikipedia articles](../corpus/articles/README.md) from
November 2023. Training contained 6,249,159 pages, 165,133,872 paragraphs and
3,559,279,376 tokens. The source retains lines but lacks a reliable heading
mark. Treat each nonleading line of **one to six tokens directly followed by a
line of at least twenty** as the start of a pair. This is a supplied measurement
rule. A heading, date, list item, line of table markup or sentence fragment can
qualify. There were 12,241,119 training pairs.

Think of a page as a sequence of pairs. Open it after its lead, then again after
each pair. The next short line can be several actual paragraphs away. End means
there is no further pair. The writer sees the first 32 tokens of the lead, the
preceding short line's ID or unknown, and the number of earlier pairs. Actual
earlier lines are supplied unless we explicitly feed predictions back. We ask
for the whole next short line and the beginning of its long follower.
Capitalization, punctuation and token order must match exactly.

We used [Similarity from Symbols](../../symbols.md) in three ways.

- **Mass.** Retain the exact spelling of a whole line as one symbol. Ask which
  lines recur across pages before checking their lengths. The same spelling can
  occur either as a heading or within text.
- **Mobility.** Align at Start or on the same previous short line. Read the
  column one place to its right in this sequence. Also align on an exact
  two-word Collection in the lead, even if the lead is far away. Inside a pair,
  the short line can become the new origin for the following words.
- **Meaning.** A line like Geography can introduce different expectations on
  different pages. Test whether keeping the lead changes which line belongs
  here, whether that line predicts actual text, and whether readers find it
  appropriate. These are checks on use in context. They do not identify a
  concept uniquely.

### Do positions identify real headings?

The [count of whole spellings](collect.cpp) found 246,251 different nonleading
lines on at least 32 training pages each. A frequent line need not introduce
much text. `References` appeared on 5,387,838 pages and directly before a long
line on 118,326. `History` appeared on 722,639 pages and before a long line on
585,416.

Requiring a following long line on at least half the pages containing the
spelling leaves 17,188 candidates of **any length**. The most common by page
count are History, Career, Biography, Personal life and Early life. Yet 2,998 of
those candidates are nine tokens long, many of them table markup. Heading status
remains a hypothesis.

We [checked the spellings](validation.py) against explicit section marks in
[WikiText-103](https://huggingface.co/datasets/Salesforce/wikitext). Of 28,350
distinct normalized titles, 488 matched development or test article titles and
lacked a matching training title. These had 4,613 marked section lines and
14,063 other rows. A match below uses just the spelling's training record.

| Training condition on the spelling       | Marked lines matched | Other rows matched |
| ---------------------------------------- | -------------------: | -----------------: |
| Present on at least 32 pages             |                3,050 |                121 |
| Also before long text on at least half   |                2,194 |                 28 |
| Instead after long text on at least half |                2,358 |                 26 |
| In the writer's inventory                |                2,879 |                 78 |

The reverse direction also works well for identifying section names. Direction
matters more when writing the next one. In a [transfer check](older.py), we gave
the writer the initial prose and preceding marked heading, and asked for every
next marked heading, including long and unfamiliar ones. It got 743 of 4,613
(16.11%) with both inputs, 470 with the prior, 408 with the lead and 61 with the
ordinal. This includes 211 of 488 first headings, 592 of 2,375 top-level
headings and 151 of 2,238 deeper headings. The two snapshots can share content
even where titles differ. These marks help interpret the proxy in the main
study.

## How a position gets a spelling

[Training](prepare.py) keeps a spelling if it starts a qualifying pair on 32 or
more pages. This yields 17,006 possible short lines. A lead cue is any
contiguous two-word Collection of ASCII alphabetic tokens seen in the visible
lead on at least 128 pages, giving 63,692 cues. No vocabulary of topics,
grammatical categories or heading words is supplied.

For each training page take one Start and the first occurrence of each known
short line as origins. Also keep a pooled column of all later places for unknown
prior lines. For each origin observe the next position, both alone and with each
cue present in that page's lead. Each cue counts once per observation. At
writing time consider matching columns with at least 16 continuations. Pick the
single spelling with the largest share of that column. Resolve equal shares by
more observations, then greater cue support. If no column qualifies, use the
origin alone. Even unavailable spellings count in the denominator. The
[plan](plan.md) and [writer](writer.py) give the remaining details. These are
operational choices for testing the paper.

## Which whole line comes next?

Here we ask what to write **if continuing**. Every real continuation counts. Of
124,207 targets, 81,591 were in the inventory (65.69%). There were 35,565 pages
with any target. A fixed answer file preceded scoring.

| Input                                           | First of 35,565 | Later of 88,642 | Total of 124,207 |
| ----------------------------------------------- | --------------: | --------------: | ---------------: |
| Most common first or later                      |           4,800 |           1,375 |            6,175 |
| Ordinal, pooling places after eight prior pairs |           4,800 |           3,187 |            7,987 |
| Previous line, look left where available        |           4,800 |           2,241 |            7,041 |
| Previous line, look right                       |           4,800 |          10,796 |           15,596 |
| Lead, distinguishing first and later            |          10,622 |           5,945 |           16,567 |
| Previous line and rotated lead                  |           2,402 |          10,166 |           12,568 |
| Previous line and own lead                      |      **10,622** |      **13,855** |       **24,477** |

Start is the same origin for every first line. Rotating the cues cycles them
among openings with the same previous ID and depth. Of 124,207 real
continuations, 13,228 had no partner and remained unchanged. Against the prior
alone the combined rule won 10,511 positions and lost 1,630. Against the lead
alone it won 8,979 and lost 1,069. Against the rotation it won 13,177 and lost
1,268. Summing the differences within each article, it won 8,497 articles and
lost 1,165. Against the lead alone these counts were 5,209 and 823 articles, and
against the rotation 10,876 and 874. Ties account for the rest. Different
articles can still share subject matter and editing conventions.

### How much survives the common answers?

- Removing positions whose lead or long follower occurs in training as a whole
  row or contains a shared run of 32 or more tokens, ignoring case, leaves
  112,726. The combined rule got 21,083, the lead 14,616 and the prior 13,612.
  The [overlap check](../corpus/articles/positions.md) is used only in scoring.
- The ten most common qualifying lines accounted for 11,136 of the 24,477 hits.
  Beyond the top 100, keeping unavailable answers, the combined rule got 6,422
  of 81,799, the prior 3,879 and the lead 2,075. Requiring also a letter at the
  start of the answer, no case-folded word in common with the visible lead or
  recognized prior line, and the no-repeat check left 47,168. Scores were 2,835,
  1,440 and 1,082 respectively.
- Table markup matters. The line consisting of a vertical bar and a hyphen
  accounted for 1,252 hits. On all 117,478 targets starting with a letter the
  combined rule got 22,028 and the prior got 13,287.
- Minimum support of 4 or 64 gave 24,677 or 23,878 hits. Restricting eligible
  answers to names followed by long text on at least half their pages reduced
  hits to 20,390.

Training agreement helped locate some reliable places. The winning cue was
unanimous on only 793 test continuations, of which 759 were exact. For shares of
at least half but below unanimity the count was 13,314 of 24,648. Below a
quarter it was 2,631 of 59,347. These are selected winning columns. Their shares
overstate future reliability.

## Stopping and writing several lines

The 63,625 pages give **187,832 openings** including 63,625 Ends. A binary
decision between another pair and End was correct 144,594 times (76.98%) with
both origins, 130,989 with just the prior and 124,207 by always continuing.
Which spelling comes next is another question.

| Decision                                                | Continue decisions | Exact lines | Exact including End |
| ------------------------------------------------------- | -----------------: | ----------: | ------------------: |
| Always End                                              |                  0 |           0 |              63,625 |
| Decide End or continue, then choose a spelling          |            147,975 |      22,316 |              52,438 |
| Let End compete with individual spellings, prior alone  |             17,125 |       6,468 |              68,718 |
| Let End compete with individual spellings, both origins |             31,035 |      12,356 |              72,946 |

A column can have a majority for continuing while no individual spelling beats
End. Letting End compete directly gave more exact complete replies but missed
many opportunities. The separate binary rule chose to continue on 114,472 of the
124,207 actual continuations. Three of its 147,975 continue decisions had no
available spelling and scored as misses.

For a stricter question, take the unconditional proposed short line and compare
it to the very next **raw paragraph** at every opening. It matched 17,450 of
187,832 (9.29%), versus 10,872 with the prior and 12,609 with the lead. A
qualifying pair began immediately at 50,170 openings. Of those 13,585 matched.
Some remaining matches are short lines without a long follower.

To [write freely](sequence.py), start from the lead and use each proposed short
line as the next origin. No author words are supplied between steps. Require the
entire prefix in order on pages long enough to have one.

| Rule                       | Two of 24,166 | Three of 16,342 |
| -------------------------- | ------------: | --------------: |
| Ordinal only               |             1 |               0 |
| Prior only                 |           200 |              48 |
| Lead only                  |         1,376 |               8 |
| Previous proposal and lead |         2,056 |             515 |
| Also let End compete       |           644 |             205 |

The 515 correct triples represented 171 distinct orders. **Every one had already
occurred** somewhere in training. The writer also proposed 7,584 unseen triples
across all 63,625 pages. The most frequent success was Early life → Career →
Personal life (49). For the third line alone, feeding back guesses got 1,005 of
16,342. Supplying the actual preceding line got 2,438. A wrong intermediate
choice can spoil a later one.

## Further tests

- [Using an unfamiliar heading as the next origin](forms.md) shows a four-step
  continuation from a lead alone, two unseen headings and a mistaken fifth step.
  Only one test article yielded an exact four-step sequence containing a new
  spelling.
- [Writing words inside the next paragraph](body.md) tests literal spelling,
  moving a Mass from an inferred interval, and exact continuations absent from
  training.
- [Reading in both directions](reading.md) tests editorial fit, recovering a
  hidden heading, revising from generated and observed material, and
  transferring rare spellings.
- [Reproduction and checks](run.md) cover the article sources, commands, small
  fixtures and full training records.
