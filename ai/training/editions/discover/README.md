# Finding the same passage in different words

We gave the procedure two unordered collections of English passages with no
addresses or links between them. It found many of the same passages in both
collections, then used their aligned positions to learn pairs of **different**
words. On 17 new books, admitting these word pairs increased first-place
recovery from **86.9% to 92.3%**. This gain depended on having versions of the
same material available in both training collections.

In John 6:10 one rendering has `seated` twice. Another has `sit` and later
`sat`. What if both can align to either occurrence? The procedure found `seated`
opposite `sit` in 21 training intervals and `sat` in only eight. Both have the
same weight when used. In this new passage the whole alignment puts the first
`seated` at `sit`, the second at `sat`. Forcing the second to match `sit`
instead reduces the best total from 80 to 48. [A blind reading](local.md) checks
examples like this, including cases where the position gives a misleading
answer.

## From Mass through Mobility

This tests [the paper's proposed recursion](../../../symbols.md) on complete
numbered passages. Some are sentence fragments. Each side first supplies 22,875
training passages from 37 books. The main comparison uses Samuel Henry Hooke's
Bible in Basic English (BBE) and Robert Young's Literal Translation (YLT). See
[all six sources and relationships](../../corpus/editions/README.md). We tuned
the comparisons on 12 separate development books, then
[froze the procedure](before.sha256).

1. **Start with Mass.** Fold case and keep alphabetic tokens. Independently sort
   each list. Align identical words in order, favoring origins available in
   fewer passages. Keep only mutual unique best answers that share at least two
   distinct uncommon origins. The first round proposed 14,882 pairs.
2. **Observe positions.** The successive agreements delimit intervals that can
   have different lengths in the two renderings. Record how often a word appears
   inside the same interval as a different word on the other side. Start and End
   are origins too.
3. **Admit possible correspondences.** With at least two supporting row pairs,
   keep a link if its support relative to the two words' exposures is greatest
   for either word. There are 3,734 such links. Each word can have several
   partners. We call this rule **Gap**.
4. **Change the origins.** Treat both literal agreements and proposed links as
   possible origins. Align each new BBE passage against every offered YLT
   passage. No query consumes an answer, and all 4,480 candidates compete each
   time. Only after recording the scores do we restore editorial addresses.

The [plan](plan.md) specifies the choices made here, including the weights and
tie rules. [Further tests](findings.md) examine what changes when learned
origins also revise the training pairs, or when a third wording serves as an
intermediate step.

## What recovered the held-out passages?

Each entry is a count of first places, with equal credit for ties. Each screen
changes the questions counted. Every question keeps the entire list of
candidates.

| Questions                | Count | Literal order | Whole-row links |     Gap | Equal distance from either edge |
| ------------------------ | ----: | ------------: | --------------: | ------: | ------------------------------: |
| All                      | 4,480 |         3,893 |           4,125 | 4,133.5 |                           4,128 |
| No overlap flag          | 3,691 |       3,157.9 |         3,357.9 | 3,368.4 |                         3,362.9 |
| No shared uncommon word  |   445 |         191.5 |           297.5 |     293 |                             301 |
| Both screens             |   396 |         161.5 |           257.5 |     252 |                             260 |
| One question per chapter |   181 |         157.6 |           172.6 |   171.6 |                           173.6 |

An uncommon word appears in at most 714 training rows in each edition. The
[overlap screen](../../corpus/editions/overlap.py) excludes shared runs of eight
projected words or entire shorter passages with training or development, across
all editions. There were 4,122 unique Gap hits, 289 gained and 50 lost against
literal order. Sixteen books gained unique hits and one was level.

**The interval itself adds little to the overall score.** Taking words anywhere
in the same recovered training pair, then using the same ordered comparison,
already gets 4,125 first places. Gap gains 67 unique hits and loses 59 against
that rule. The whole-row rule leads on questions with no shared uncommon word.
We get stronger evidence for using a set of possible partners in order than for
this precise way of finding those partners.

**Common material matters.** Using the same half of the training books for both
editions gave 4,104 or 4,117 first places. Using opposite halves gave 3,830 or
3,840, below literal order. The difference persisted with equal counts of
proposed training pairs and separately with equal partner counts for each
question word. These texts share a tradition. This experiment gives little
reason to expect the same gains from unrelated bodies of English.

**A good passage match can contain bad word matches.** In 64 selected cases
where two learned partners competed at equal weight, two blind AI readers both
judged the selected word a direct counterpart in 39 cases, the alternative in
two. A simple choice of the closer relative position got 38 on the same
comparisons. In a separate panel, eight choices judged unconnected by both
readers were each sufficient to recover a correct answer. The
[local results](local.md) describe selection, disagreement and individual tests.

**One new alignment can enable another.** In a
[trace through the training rows](recursion.md), three early links allow the
learner to propose `neighbour` → `friend`. Removing any one of them during
retraining makes a later Job passage drop from first to third, even though none
of those earlier BBE words appears in the question. This is a selected example.
Overall, rediscovering the training pairs recovers 2,417 more correct
associations, with little advantage in first places over a control that selects
more partners without rediscovering the rows.

The task supplies a complete question and candidate texts. It tests one
ingredient of construction, the choice among possible occupants of positions. It
leaves writing an unseen continuation open.

- [Detailed findings and controls](findings.md) include disjoint spellings,
  further editions and recursive discovery.
- [Reproduction and file guide](reproduce.md) includes independent checks and
  compact tables for [development](tables/dev-results.tsv) and
  [test](tables/test-results.tsv).
