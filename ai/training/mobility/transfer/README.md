# Using Similarity of Mobility to construct something new

**The program can learn some substitutions independently and combine them in a
sentence it has never seen. Choosing when to use them is the harder problem.**
Here is a complete example from PG-19 book `pg29581`, paragraph 743.

> The shocked lady looked uncomfortable.

Three independent lookups in the [100-million-token map](scale/mutual.tsv) give
the following results. Each word chose the other over every competing word, in
both directions.

| Original      | Substitute | Shared neighbor pairs | Distinct pairs in either word |
| ------------- | ---------- | --------------------: | ----------------------------: |
| shocked       | annoyed    |                   146 |                           924 |
| lady          | gentleman  |                 1,152 |                         8,466 |
| uncomfortable | uneasy     |                   155 |                         1,325 |

> The annoyed gentleman looked uneasy.

All three replacement pairs were new at the distances used in this sentence.
Each pair had appeared somewhere at other distances or in the opposite order.
Two independent readers accepted all seven changes, including the three doubles
and the triple. The original was accepted automatically.

Run the example from the repository root. Only Python and the saved maps are
needed.

```sh
python3 -m ai.training.mobility.transfer.show --subsets
python3 -m ai.training.mobility.transfer.show "The dog jumped over the fence ." --at 1 2 5
```

The second command actually produces **“The horse leaped over the fence.”** The
map chose `horse` for `dog` and `leaped` for `jumped`. It had no qualifying
partner for `fence`. This is a grammatical two-word change. The three-word
example with `cat` and `wall` is possible when those partners are provided. The
program did not learn those two pairings as its first choices. The
[lookup](show.py) preserves supplied token boundaries and case. It can show all
subsets of up to three changes. It makes no claim about the grammaticality,
novelty or sense of an arbitrary prompt.

## How often can we make three changes?

In [ordinary use without any novelty requirement](unrestricted/README.md),
213,479 of 526,570 short paragraphs (40.54%) offered three editable positions.
When we chose an eligible paragraph at random and made three random changes,
blind reviewers accepted 1,749/2,000 (87.45%). This estimates **35.45% of all
short inputs** with a grammatical result on one try. When we sampled uniformly
from all 5,678,790 possible three-position changes, 1,713/2,000 (85.65%) passed.
Marking the target positions for new readers gave 1,725/2,000 and 1,692/2,000
respectively. The earlier tests below deliberately restrict the available
positions to measure transfer to unseen combinations.

## Three different questions

### 1. If the pairs are right, can we use them elsewhere?

**Yes, often.** We took `dog ↔ cat`, `jumped ↔ leaped` and `fence ↔ wall` as
supplied, then tested each direction in real book paragraphs. Every use needed
at least one new signed adjacency relative to Brown training. The initial 50/50
successes led to a second census in 1,000 other books. In 382 books with an
eligible use, **621 of 628** changes passed, four failed and three were unclear.
Requiring both sides new gave **203 of 209**.
[Per-word results and limitations](single/books-results.md).

### 2. Can the program discover good pairs without those hints?

**Sometimes.** In [Similarity from Symbols](../../../symbols.md), observations
tell us where a symbol has been. The question is where else it can go. The
experiments used only the supplied tokens, their occurrence counts and their
positions. The readers judged the results afterward. No part-of-speech labels,
embeddings, language model probabilities or reader feedback entered the maps.

- **One-way coverage failed.** Maximizing the fraction of A's positions also
  seen with B just maximizes the shared count for a fixed A. It often selected
  `the` or `and`. Only 94/640 held changes passed using immediate positions. A
  count-matched version reached 554/640 on the same questions.
  [All nine rules](single/README.md) missed 95%.
- **More observations did not repair that rule.** At 100M tokens, with at least
  90% coverage, 100 shared positions and one new required adjacency, only
  [14/96](scale/README.md) changes passed. In the
  [overlap tables](single/bands.md), 142 of 143 populated cells failed the 95%
  requirement even using only unanimous errors. The exception passed 3/3, then
  373/418 other Brown uses and 809/1,012 book uses.
- **Mutual choice using complete positions worked better.** For each word keep
  the ordered pairs of immediate neighbors witnessed together. Count the shared
  pairs divided by the distinct pairs in either set. Require each word to choose
  the other uniquely, at least 100 shared pairs and a score of at least 0.10.
  These last cutoffs were motivated by
  [the supplied example](scale/examples.md). The rule found 1 pair at 1M, 59 at
  10M and **606** at 100M. These maps used the whole observed lowercase
  alphabetic vocabulary. The directional scale check used a fixed vocabulary.
- **Coverage matters.** At 100M, 1,365,692 of 6,542,361 held positions had a
  partner. Only 203,791 required a new signed adjacency. With one such use per
  source word, **1,148/1,212** passed. Six uncertain judgments leave 95%
  unresolved. With both sides new, **1,031/1,122** passed. With one use per
  book, it was **1,751/1,929**. Both of the latter inventories failed 95%.
  [Automatic discovery and coverage](learned/README.md).
- **There is evidence for individual directions.** Of three directions picked
  for a fresh check after discovery, `men → people` passed 249/250 and
  `then → now` 248/250. Both cleared the planned positive test for their
  respective book inventories. `now → then` at 243/250 remained undecided. The
  same rule on new pairs failed.
  [Fresh books and fresh pairs](single/books-results.md).

### 3. Do three substitutions compose?

Count the unmodified original, every single and double, and the triple. For the
operational result **make all three changes before seeing a grammar judgment**.
The last column asks a different question, using a reader's knowledge that all
three single changes worked.

| Training and novelty requirement                                                                              |                 Eligible books or rows | Triples passing | Triples passing when all singles passed |
| ------------------------------------------------------------------------------------------------------------- | -------------------------------------: | --------------: | --------------------------------------: |
| [Brown to held Brown](compose/README.md), new signed distances                                                |                      616 of 5,775 rows |         411/616 |                                 404/416 |
| [100M books to books](compose/books/README.md), new signed distances                                          | 1,063 of 2,000 books, first 600 tested |     **527/600** |                             **519/523** |
| [Brown to books](compose/unseen/README.md), no two replacements in the same training sentence at any distance | 1,640 of 2,000 books, first 600 tested |     **413/600** |                             **379/392** |

All three rows required at least two adjacent edits. The first two rows require
all three pairs of replacements to be new at the resulting signed separations.
In the last row even their co-occurrence in either order was new. With the 100M
map, that stronger test yielded **zero adjacent cases** in the same 2,000 books.
Relaxing adjacency yielded four. All four passed, far too few to establish a
general rate. Brown units were sentences, while PG-19 units were paragraphs. The
corpora, map restrictions and tests differ. These rates do not isolate the
effect of corpus size.

In the 100M test 63 of 68 failed triples already had a failed single. For
example, `each sheep` became `each cattle`. That is a failure to recognize where
a word can go. There are also genuine interactions. In a
[deliberately selected challenge](compose/README.md#a-separate-stress-test-for-articles),
`a director` and `the editor` both worked, but `a editor` did not. On the
broader Brown test 23/416 had a failed combination after the singles worked. A
second panel reproduced seven of those specific failures and found 13 others.
Near 5%, judgment differences matter.

## Can the program recognize the risky uses?

The strongest practical clue so far comes from looking at **which** position
would be new. If an immediate neighbor was seen with A on that side but never
with B, mark that change as risky. Allow a position new to both. In one book,
changing `come` to `go` produced both “Miss Bennett had go up in the lift” and
“she heard Bruce go up in the lift.” The first triggered the warning because the
training text contained `had come` but no `had go`. The second passed because
neither `Bruce come` nor `Bruce go` had been seen. Both readers rejected the
first and accepted the second.

In a [fresh comparison](learned/local.md) across 923 books, the changes without
the warning passed 870 times, compared with 792 with the warning. Holding the
book, word pair, missing side and other neighbor fixed reduced the gap to 2.81
percentage points in 1,317 comparisons and 2.80 points in another 1,715. In the
second group, 1,578/1,715 changes with a warning passed, compared with
1,626/1,715 without one. The second check had 94.3% power to detect two gains
per loss under the planned sign test model.

On a separate 4,000-book construction test, 2,093 books offered a novel triple.
Searching for one that cleared the warning found an answer in 809 books. On
those books, 735 passed compared with 707 using the first available triple.
Falling back to the first available triple elsewhere gave **1,848/2,093**
instead of **1,820/2,093**. This is a useful distinction, still short of a 95%
rule.

## What the numbers mean

We chose 95% grammaticality as a practical target. We tested grammar as written,
even when a change was absurd. The experiments do not show that the words have
the same Meaning or that the new sentence is true. Each study describes how it
chose uses before grading, including any earlier results that motivated a
follow-up. A selected use per word, a selected use per book and a random word
position give different answers. Do not pool them.

We used complete inventories where feasible, exact tests with explicit
alternatives for sampled claims, and independent model readings with review of
disagreements. The power calculations address sampling within fixed inventories.
They do not cover shared reader bias or justify a rate for all English. The
reports retain exclusions, uncertainty, reader votes, source coordinates, replay
instructions and verification code. In particular, the programs cannot use
reader judgments of successful singles as a way to generate a triple. Those
conditional results locate the failure.

[Training index](../../README.md) · [Evaluation criteria](../../goals.md) ·
[English data](../../corpus/README.md)
