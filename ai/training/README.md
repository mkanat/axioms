# Learning English from Mass, Meaning and Mobility

[Full guide and experiment index](guide.md) ·
[English corpora](corpus/README.md) · [The paper](../symbols.md) ·
[Open questions](#open-questions) ·
[What was saved and what remains](checkpoint.md) ·
[Try a prompt](prose/live/README.md)

**What we have learned so far, December 31, 2026.** The best evidence is for
learning where things go. We can find words without spaces, discover exchanges
between words, move participants while preserving a statement and sometimes
write a new ending that carries the right name. **Several quite different
Meanings can occupy exactly the same positions.** This becomes the central
difficulty when the writer has to decide for itself what to say next.

## One example of recursion

Give the writer **Tom's wife is three**. A previous English utterance begins
with `My wife` and ends with `years younger than I am.`

1. Other rows show how a change from `My` to `Tom's` can affect a later
   position. The writer changes `I` to `he`. Now it has `he am.`
2. Take that change as a new origin. In 167 of 254 other observations the change
   from `I` to `he` accompanies a change from `am` to `is`.
3. It writes **years younger than he is.** This is the exact held-out ending.

[See both source utterances, the votes and the failures](guide.md#one-changed-word-can-call-for-another).
With four words supplied, changing the source ending recovered 7,048 of 94,693
complete endings, compared with 5,883 by copying. The second pass alone
accounted for **14 gains and five losses**, all from three contributors. The
example shows how recursion can work. It overstates how often we needed it.

## What transfers between the three components?

| Start with                                                                                     | What happened                                                                                                                                         | What limited it                                                                                                                             |
| ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mass**. Erase even the training spaces in 403 million English letters.                       | [Positions of recurring strings](wordspaces/README.md) recovered words at 79.23% F1, a measure combining precision and recall.                        | Only one of 1,760 long paragraphs came back perfectly.                                                                                      |
| **Mobility**. Which words have been seen at the required distances to the left and right?      | [The two neighbors](mobility/README.md) admitted the original word in 534 of 570 trials at full book scale.                                           | The median nonempty answer set had 6,087 possibilities. All three unique answers were wrong.                                                |
| **Meaning**. Which words fit both the supplied position and other, more restrictive positions? | In [410 groups of four](bridges/README.md), readers judged 204 of 820 proposed pairs interchangeable, against 30½ on average after swapping partners. | They also found 58 opposites. A shared position alone cannot tell us which relationship holds.                                              |
| **Back to Mobility**. Try a partner's follower where it had never been seen.                   | [3,173 of 6,801](bridges/README.md) proposed combinations appeared in at least two further books, against 2,124 with partners swapped.                | Simply counting shared restricted positions did about as well. Predicting a new placement is easier than preserving the author's assertion. |

**A practical lesson is to keep the original occurrences.** If each column comes
from a different row, all the positions can agree on an answer that makes no
sense. Even [identical pair counts](senses/README.md#why-keep-sentence-rows) can
conceal opposite answers. Keep proposed relationships separate from
observations. Repeatedly treating our own
[proposals as observations](recursion/README.md) can send the result into a
cycle.

## Can we construct more than a missing word?

- **Change a statement into a question.**
  [Moving words around a changed final mark](questions/README.md) reproduced 183
  of 228 questions where two reference writers agreed. They received 240
  requests.
- **Change who occupies each position.** Two readers agreed the statement
  survived [moving the participants](participants/README.md) in 62 of 72 short
  utterances and 39 of 96 longer passages.
- **Move an entire paragraph.** Remove a paragraph and close the gap. Accounting
  for the relationships that insertion would break raised
  [correct placement](hierarchy/README.md) from 10.27% to 16.69% on 1,955
  trials. Uniform placement would give 2.97%.
- **Write a previously unseen phrase.** An article introduced the Institut du
  Bosphore. After the first 30 tokens, ending in `The stated mission`, the
  writer supplied **of the Institut du Bosphore is**. Other articles taught
  where to repeat an opening phrase of variable length. Those six tokens never
  occurred together in 3.56 billion training tokens. Across 2,774,261 openings,
  [using this return selectively](recurrence/README.md) improved exact sixes
  from 196,881 to 200,425 against a strong literal comparison.

**The clearest reserved test of Mobility** asked whether to repeat an earlier
expression in a new place. On 31,567,164 eligible openings,
[allowing the move whenever its vote won](prose/returns/README.md) lost 7,627
exact sixes against literal continuation. Requiring evidence that different
expressions had made that move, or that the surrounding text matched through a
boundary, gained 7,499. This is about 0.024 percentage points overall. It
changed just 87,703 replies in that comparison. After excluding paragraphs with
long training matches, the unrestricted version gained 675 and the selective
version gained 6,512.

## Can we continue an arbitrary prompt?

The [2026 prose study](prose/README.md) uses 3.39 billion training tokens.
**These results are from development.** Each row below asks a different
question. The [combined writer](prose/combined/plan.md) can use earlier
paragraphs, the current opening and changes seen between aligned rows. The
literal comparison uses matching endings of the opening in training.

| What the writer gets                                                                                                               |  Exact agreement with the author | Literal comparison |
| ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------------: | -----------------: |
| [A fresh true opening each time, predict one position including End](prose/combined/tables/dev.next.panels.tsv)                    | 11,792,324 / 34,488,176 (34.19%) |             33.28% |
| [A fresh true opening, write all six positions together](prose/combined/tables/dev.six.panels.tsv)                                 |   2,035,155 / 31,573,483 (6.45%) |              6.05% |
| [One sampled opening per selected article, continue on the writer's own text for 36 positions](prose/free/tables/dev.outcomes.tsv) |               58 / 3,167 (1.83%) | 59 / 3,167 (1.86%) |

Counts for six and 36 require that many positions left in the original. The
writer never gets that length. Different openings within an article overlap.
Exact agreement rewards copying and can miss good alternatives.

**Fresh writing exposed a larger problem.** On
[96 newly written openings](prose/prompts/README.md), two blinded agent readers
both accepted the join, grammar and fit of the combined reply 14 times through
six positions or an earlier stop. Six of those reached six positions. On 72 long
requests, no full 36-position reply passed all three checks with both readers.

In [72 invented sets of records](prose/prompts/tables/roles.tsv), we varied
names, their order and their location. Repeating the wording retrieved the right
complete name 10,368 times in 10,368 trials. A simple copy rule did just as
well. **Rewording the request gave zero complete names** with the combined
writer. These are controlled variations of the same records, so the counts do
not measure how often this will happen in everyday English.

**Giving the writer an earlier version changes the problem.** On the
[reserved revision test](revisions/continuation/test.md), we supplied a full
older paragraph and the new opening through the first visible difference. The
writer inferred where to resume the old text. It recovered 1,623 of 16,200
continuations through 36 positions, compared with 671 for the baseline. Using
that inference just once gave 1,617. Much of the benefit came from finding the
right place to rejoin the source. Even after excluding six-position targets
found in the inputs, training prose or either training lead collection, the
writer recovered 3,582 of 63,833 eligible targets. An additional check for
previously seen letter strings left 637 of 45,217.

## Open questions

The [study record](checkpoint.md) distinguishes completed comparisons from
paused studies, with links to the saved data and procedures.

| Work in progress                          | What would count as new evidence?                                                                                                                                                                                                                           |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Completion and stopping                   | Repeat the writing comparison on reserved articles and books. Check whether longer replies remain coherent after the first error, with copied passages and repetitions counted separately.                                                                  |
| Recursion                                 | [Follow a proposed change](reciprocity/README.md) through further changes. Compare with one pass and with partial matches given the same opportunities.                                                                                                     |
| Preserving facts across different wording | Compare [article revisions](revisions/README.md), [English editions](editions/discover/README.md), [simpler accounts](simple/README.md) and [short descriptions](descriptions/README.md). Try writing in both directions and check for a changed assertion. |
| Questions and names                       | Find the relevant passage and the boundaries of its answer without supplied choices. Change names, reverse the participants or remove the answer and test whether the writer follows.                                                                       |
| Corpus size                               | Train on increasing sets of whole articles. Count what new positions contribute separately from additional copies of the same passage.                                                                                                                      |

## Try it and check the evidence

```sh
python3 -m ai.training.example.run
python3 -m ai.training.inspect.run --paper-only
python3 -m ai.training.parallel.run --prompt 'Box A holds wool.|Label A reads wool.|Box B holds silk.|Label B reads'
```

These examples work from the repository root without downloads. The second makes
a page where you can change the origins or remove a witness. The third uses the
supplied rows to finish the second label.

The [full guide](guide.md) links to the individual designs, controls,
counterexamples and reproduction commands. The writers record and compare forms,
positions and original rows. Their voting and stopping rules are experimental
choices built on the paper. They use no fitted language model or external
grammar. Agents helped design prompts and judge outputs. They share an
underlying model and can make related errors. There has been no human reading
study. [Corpus sizes](corpus/README.md) include punctuation and overlapping
editions and extractions, so they cannot simply be added.
