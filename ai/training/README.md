# Learning English from Mass, Meaning and Mobility

[Constructing new sentences by Similarity of Mobility](mobility/transfer/README.md)
· [Open candidate sets and grammaticality](mobility/open_set/README.md) ·
[Research goals and evaluation criteria](goals.md) ·
[All-to-all relationships and recursive matrices](allpairs/README.md) ·
[Full guide and experiment index](guide.md) ·
[English corpora](corpus/README.md) · [Voynich manuscript](voynich/README.md) ·
[Constructing Voynich words and lines](voynich/construct/README.md) ·
[Joint positions and Meaning](voynich/construct/conditional/README.md) ·
[The paper](../symbols.md) · [Open questions](#open-questions) ·
[What was saved and what remains](checkpoint.md) ·
[Try a prompt](prose/live/README.md)

**For new experiments**, start with supplied tokens. Score **Mobility on
grammatical correctness alone**, even when the result makes no sense. Logical
coherence is a future goal for Meaning. Mass discovery and recursion are
deferred. In the
[Experiment 1 grammar review](allpairs/condition/logical/README.md#follow-up-on-grammar),
adjacent matching produced grammatical sentences on 64.85% of 4,908 Brown gaps
and one matrix level on 60.53%. Both sides of each gap were visible.

[Why did the Brown completions break grammar?](allpairs/condition/logical/errors/README.md)

**January 1, 2027.**
[How often can we make three substitutions without requiring novelty?](mobility/transfer/unrestricted/README.md)
The 606 pairs learned from 100 million book tokens offered three changes in
213,479 of 526,570 short paragraphs (40.54%). On one random try per answerable
paragraph, 1,749/2,000 passed a blind grammar review. That gives an estimated
**35.45% of all short inputs** with a grammatical result on one try. Counting
every possible three-position choice equally gave 1,713/2,000 passes. A second
reading with the target positions marked gave 1,725/2,000 and 1,692/2,000
respectively. The 0.60% coverage in the earlier test measured eligibility for a
specific novelty requirement.

**January 1, 2027.**
[Can we learn substitutions independently and combine them?](mobility/transfer/README.md)
From 100 million book tokens, 606 word pairs chose each other by sharing
complete neighboring positions. Three simultaneous changes were grammatical in
**527 of 600** new paragraphs where no two replacements had occurred at their
new signed distances. When all three changes separately passed a grammar review,
519 of 523 triples passed. The program had no access to those reviews. With a
smaller Brown map,
[requiring no two replacements ever to have shared a training sentence](mobility/transfer/compose/unseen/README.md)
gave 413 grammatical triples in 600 attempts.

**Findings through December 31, 2026.** The best evidence is for learning where
things go. We can find words without spaces, discover exchanges between words,
move participants while preserving a statement and sometimes write a new ending
that carries the right name. **Several quite different Meanings can occupy
exactly the same positions.** This becomes the central difficulty when the
writer has to decide for itself what to say next.

We also tried the systems on the
[Voynich transcription](voynich/construct/README.md). They proposed 537 new
spellings later confirmed on withheld folios in 5,000 attempts. An
[ordinary letter chain](voynich/construct/writing.md#does-an-ordinary-letter-chain-do-as-well)
found 693. Given the signs of a line in order, the program sometimes recovered
all its spaces even when it needed several new spellings. An
[ordinary sign chain](voynich/construct/spaces.md#ordinary-methods-do-better)
did that much better too. The
[same tests on equal amounts of English](voynich/construct/size.md) help explain
why whole-line completion remains difficult on both texts.

[Keeping positions together](voynich/construct/conditional/README.md) helped
distinguish which word occurred in a particular position in English. In a
[blinded grammar review](voynich/construct/conditional/grammar/README.md) of
two-candidate choices on full Brown, moving from pairs to triples raised
estimated grammatical successes per attempt from 83.69% to 85.16%. For
[four uses of one spelling](voynich/construct/conditional/uses/README.md),
agreement across three batches of books and two comparison rules identified the
pairing with matching Meanings 1,126 times in 2,284 decisions. The system
abstained on 7,377 other questions. Chance is one in three.

[Generating all matching words](mobility/open_set/README.md) on Brown added
44,882 candidates by Similarity of Mobility. An estimated 74.9% were
grammatical. A stricter follow-up kept only sets of up to 50 words previously
seen with all four surrounding positions together. With five million book words,
1,145 of 1,197 candidates passed, covering just 242 of 4,194 gaps.

## What do the matrices determine?

**A Mass, an occurrence of that Mass and a proposed Meaning are three different
things to keep track of.** An [all-to-all matrix](allpairs/README.md) can store
the positions observed for every pair. Give its cells the actual aligned rows
and each cell can open into another matrix, asking more questions about the same
occurrences. [Try it on an example](allpairs/explorer/README.md).

- **Do the clues have to occur together?** On 71,387 gaps between letters,
  [separate columns](allpairs/distinctions/README.md) left both boundary choices
  open every time in the full Wikipedia reference. A single shared occurrence
  isolated the recorded answer 61,681 times. In five cases
  [removing any one clue](allpairs/distinctions/letters.html) brought the rival
  back. For word placement, demanding all eight clues often removed the actual
  answer too.
- **What counts as one observation?** The same complete paragraph places
  Louisville in Jefferson County in two
  [different states](allpairs/distinctions/scope/README.md). The rest of the
  article supplies a distinction missing from that paragraph.
- **What remains recoverable?** In Brown, Books and WikiText, the pooled counts
  of every three positions with their signed offsets determine every training
  row with its repetitions. In
  [37.3 million PG-19 paragraphs](allpairs/recover/pg19/README.md) the minimum
  is four. In English Tatoeba even four positions leave
  [3,381 possible collections](allpairs/recover/README.md). Five suffice. With
  positions measured from a fixed start, four suffice there too.
  [Shuffling all tokens](allpairs/shuffle/README.md) in Brown and Books left
  their minimum relative order at three in five runs each. With
  [300,000 invented words](allpairs/invented/README.md), uniform random
  sentences required two positions and inverse-rank draws required three.
- **What happens if we keep going?** Reusing every pair that shares a column as
  a new origin
  [connects 99.97% of Brown word and punctuation pairs](allpairs/saturation/README.md)
  within three passes. Requiring more clues to hold together at one occurrence
  instead [narrows the evidence](allpairs/condition/README.md).
- **Does the comparison matter?** Even for the same three words, asking which
  follows the origin and which shares its neighbors can give opposite answers.
  Keeping [both comparisons](allpairs/questions/README.md) recovered 1,181 of
  1,268 decisions. A single answer per triple could get at most 905.
  [Finding an attribute like `young`](allpairs/analogy/README.md) still leaves
  us to establish which young animal belongs with which adult.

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

**Knowing where an edit belongs helps.** Given the old expression and where a
replacement belonged, [the revision writer](revisions/meaning/test.md) recovered
10,236 of 24,598 exact replacements against 9,394 by choosing the most common
exchange. At new positions, using the most common exchange partner to break a
tie scored 52.17% against 52.14% for a partner chosen by ordinary positions. And
in a blinded comparison, both readers judged only 32 of 128 preferred direct
exchanges equivalent in their new context.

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
version gained 6,512. A [further check](prose/returns/shorter/results.md) raised
the selective gain to 8,238 over the simplest literal writer. The gain from that
extra step reversed by 24 positions when the writer simply asked again every
six.

[Moving words without being told where to edit](revisions/movement/README.md)
was much harder. Among 62,581 article openings the writer offered 175 changes.
The new local passage appeared in 96 places, against 43 for keeping the old one.
For complete paragraphs it gained just 28 and lost 27.

## Can we continue an arbitrary prompt?

The [2026 prose study](prose/README.md) uses 3.39 billion training positions.
**These figures are from reserved articles.** Each row asks a different
question. The [combined writer](prose/combined/README.md) can use earlier
paragraphs, the current opening and changes seen between aligned rows. The
strong literal comparison uses matching endings of the opening in training.

| What the writer gets                                                                                     |  Exact agreement with the author | Strong literal comparison |
| -------------------------------------------------------------------------------------------------------- | -------------------------------: | ------------------------: |
| [True opening each time, predict one position including End](prose/combined/tables/test.next.panels.tsv) | 11,813,268 / 34,462,828 (34.28%) |                    33.39% |
| [True opening each time, write six positions together](prose/combined/tables/test.six.panels.tsv)        |   2,072,900 / 31,567,164 (6.57%) |                     6.18% |
| [One sampled opening per article, continue on the writer's words for 36 positions](prose/free/README.md) |               52 / 3,136 (1.66%) |        49 / 3,136 (1.56%) |

Counts for six and 36 require that many positions left in the original. The
writer never gets that length. Different openings within an article overlap.
Exact agreement rewards copying and can miss good alternatives. Excluding
paragraphs with long training matches left **zero exact 36-position answers for
either writer in 2,910 sampled openings**.

**How much did we assemble?** Of the 2,072,900 exact sixes, only
[7,196](prose/combined/checks/README.md) were missing from both training and the
visible article. There were 23,812,909 opportunities for such a reply. **Even
with the answer visible to the checker**, relaxing the votes left at most
[128,778 reachable targets](prose/combined/checks/README.md#what-repeated-on-reserved-articles)
(0.54%) under the tested single-exchange rules. Better voting alone has a
limited reach here.

At twelve positions, the [full comparison](prose/combined/chains/test.md) found
5,860 exact answers missing as a unit, against four for direct article
alignment. In 1,543 cases replacing either decision with the direct article
choice would break the answer. This is a measurable use of a second origin, and
still rare.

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

The [earlier study record](checkpoint.md) distinguishes completed comparisons
from paused studies. The [matrix experiments](allpairs/README.md) track the
follow-up on representation, recursion and the choice of comparisons.

| Question                                  | What would count as new evidence?                                                                                                                                                                                                                           |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Completion and stopping                   | Test whether the article findings transfer to books. Check whether longer replies remain coherent after the first error, with copied passages and repetitions counted separately.                                                                           |
| Recursion                                 | Determine which [second changes](reciprocity/README.md) can be recognized before writing, and when another pass starts to erase evidence.                                                                                                                   |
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
