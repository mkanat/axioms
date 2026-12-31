# When should an earlier position change the next word?

On 48,351 unseen PG-19 paragraph openings, the strongest local rule in the
[earlier experiment](../completion/positions.py) recovered 12,746 actual next
tokens. Counting matching positions across the full prompt recovered 12,325. The
question here is whether the longer alignment still **permits the local
choice**. Asking that question raised the count to **12,904**. The advantage
survived a [passage overlap check](#how-much-depends-on-repeated-passages) on
both PG-19 sets. With the original sampling limit, Wiki's entire 17-hit
advantage came from prompts flagged by that check.

## A test of Mobility

In [Similarity from Symbols](../../symbols.md), alignments give evidence about
where a Mass can occur. A
[Collection](../../symbols.md#alignment-of-collections) can have its own
alignment. Here the unobserved next position is zero. We ask whether one
occurrence satisfies the requirements of a whole Collection of origins at −1,
−2, −3, and farther left.

1. Start with
   [`nearest`](../completion/README.md#change-the-origin-after-each-word). It
   favors a Mass whose second best supporting paragraph has the greatest number
   of matching positions among the last three. Break ties by the number of
   paragraphs reaching that support, the best alignment and then the earliest
   retained occurrence.
2. Within those **same sampled witnesses**, require all three final Masses in
   order and extend the Collection left by one position at a time. Keep an
   extension only when some next Mass occurs after the whole Collection in at
   least two training documents. Stop at the first failure.
3. If no extension succeeded, keep the local choice. Otherwise examine the
   longest successful Collection. **Keep the local choice if even one surviving
   occurrence permits it.** Only in its absence, choose the alternative
   supported in two documents with the most distinct supporting paragraphs.
   Earliest retained occurrence breaks ties.

Step 3 is called `veto` in the [code](origins.py). This asymmetry is our
experimental decision. We require stronger evidence to displace a proposed Mass
than to keep it. Two source IDs can still contain duplicated text.

### What changes in actual paragraphs?

For “i am sorry to find from” in PG-19 development book pg44912, the 155
occurrences of “to find from” favored **the**. Training paragraphs 14720174 and
31762781 both supplied “i am sorry to find from **your**”. No paragraph supplied
the corresponding six-token ending followed by **the**. The author wrote
**your**.

The same rule failed in book pg28776. The 120 occurrences of “you going into”
favored **the**. Extending back through `, " are you going into` produced **a**
from paragraphs 5864215 and 31548801. The author wrote **the**, demonstrating a
use the full training index lacked.

These are the first development win and loss with alphabetic proposals and
target, at least two extra positions accepted and all witnesses of the last
three positions included. Paragraph numbers start at zero.

## How we chose the rule

All decisions about the primary rule used PG-19 development books. We used the
[broad passage screen](../corpus/overlap.md) on development and test, excluding
18 development books and 41 test books. Of 17,515 eligible development openings,
`nearest` hit 4,318. Requiring two documents at the local width alone gave
4,316. Always taking the winner of the longest consecutive Collection gave
4,344. Continuing after a gap and accepting any corroborated earlier position
gave 4,168. Requiring a new adjacent pair beyond each gap gave 4,309. In each
case all accepted positions must hold jointly in each witness.

After these results, we tested requiring at least two consecutive additional
positions (4,355), retaining an attested local choice (4,371), and both
restrictions (4,356). We froze the development winner before evaluating the
following sets. See [all comparisons](results.tsv).

- **Starts** repeats the [48,351 earlier prompts](../completion/positions.py).
  It excludes openings used in the earlier free-generation panel. This is a
  follow-up to a known comparison. We reproduced the local counts of trials,
  answers, alphabetic targets and both hit totals for all 58 contributing books.
- **Interior** uses positions 25–40 of the same PG-19 test books' paragraphs to
  predict position 41. This changes the window and shares documents.
- **Wiki** uses the separate WikiText-103 train index and test articles.
  Starting at position 14 and then every 17 positions, take 16 tokens and
  predict the next. These new nonoverlapping trials provide a cross-corpus
  replication.

In each set we case-fold, require an alphabetic final prompt token, keep each
prompt once and reject entire prompts already in the training index. Punctuation
and row End are possible answers. The predictor receives only the visible prompt
and training evidence. An unknown final Mass causes abstention, scored as a
miss. Alphabetic targets are a reporting subset. No rule knows which targets are
alphabetic.

## What happened on test

The order controls run the same veto after changing only the older visible
positions. `reverse` reverses them and `rotate` moves the first half, rounded
down, to the end of that older portion. Rotation preserves most neighbors. Every
comparison has the same visible Masses, last three positions, candidate
witnesses and opportunity to abstain. The changes in order affect how often
longer Collections qualify.

| Sample   | Trials |  Local |   Veto | Gain in percentage points | Reverse | Rotate |
| -------- | -----: | -----: | -----: | ------------------------: | ------: | -----: |
| Starts   | 48,351 | 12,746 | 12,904 |                    +0.327 |  12,642 | 12,670 |
| Interior | 25,727 |  6,235 |  6,340 |                    +0.408 |   6,205 |  6,195 |
| Wiki     |  8,960 |  2,158 |  2,175 |                    +0.190 |   2,151 |  2,157 |

A win fixes a local error. A loss spoils a correct guess. In the remaining
changes both answers missed. The [document counts](documents.tsv) compare total
hits per book or article, since prompts within a document share context.

| Sample   | Changes | Wins | Losses | Alphabetic hits, local → veto | Documents better / tied / worse |
| -------- | ------: | ---: | -----: | ----------------------------- | ------------------------------- |
| Starts   |   2,731 |  426 |    268 | 8,556 → 8,684 of 38,321       | 33 / 12 / 13                    |
| Interior |   1,579 |  217 |    112 | 4,678 → 4,766 of 21,492       | 36 / 15 / 8                     |
| Wiki     |     249 |   39 |     22 | 1,696 → 1,708 of 7,496        | 17 / 33 / 9                     |

Giving every document equal weight yields gains of 0.187, 0.443 and 0.308
percentage points respectively. Removing any single document leaves a positive
pooled difference on each test. The Wiki result rests on just 61 changes for
which one proposal was right. The observed gain is small and exact recovery
penalizes valid alternatives. Passage overlap changes the interpretation of the
Wiki comparison below.

### Why keep the local answer?

Always following the longer Collection (`run`) changed 7,354 starts. In 4,623 of
them the original choice was still possible. There the longer Collection
corrected 677 guesses while spoiling 806. Retaining those local choices saved
129 hits. The 2,731 remaining switches yielded the net gain of 158. Permitting
isolated origins after gaps (`skip`) instead scored 12,190. Requiring a separate
adjacent pair after a gap (`pair`) scored 12,663.

We then checked two possible explanations against the original occurrences.

- **Does one witness really help?** Of the 4,623 disagreements where the local
  choice survived, it had exactly one sampled occurrence in 1,582 (`one`).
  Keeping that choice recovered 249 targets (`one_kept`), against 211 for the
  longer winner (`one_missed`). This difference was +18 on Interior and +2 on
  Wiki.
- **Did sampling create the absence?** The shared index samples up to 1,024
  occurrences of a three-position Collection (`capped` counts prompts above that
  limit). Every replacement passed a [check](audit.py) for the exact extended
  Collection and proposed Mass in the two cited source documents. We searched
  the full index again for the local choice after the same Collection. In 765 of
  the 2,731 switches that choice did occur outside the sample (`recovered`).
  Those changes earned 93 wins and 87 losses. In a development example, we
  examined 1,024 of 9,651 occurrences of “some time in”. Six supported “on for
  some time in **silence**” and none supported the same phrase ending with
  **the**. The latter does occur elsewhere in training. Where the entire index
  lacked such a witness, the gain was 152 of the 158 net hits on Starts, 87 of
  105 on Interior and 17 of 17 on Wiki.

These are observations about a finite collection of writing. A missing
occurrence cannot establish that a word is forbidden. Although every full prompt
was unseen, every successful switch reused a shorter phrase. This shows how
evidence of Mobility can narrow the choice of a Mass. It leaves open the
separate problem of inferring Meaning.

## How much depends on repeated passages?

An unseen prompt can still end in a familiar passage. After the initial
comparison we [screened every prompt](passages.py), including ones where the two
methods agreed. This diagnostic uses hidden text to the right. It cannot be used
to predict a continuation.

Mask the answer. Look anywhere within a training paragraph for at least four
tokens from the end of the prompt, then any one token, then at least one
matching token immediately after the answer. Require at least **eight** matching
tokens in total **outside** the mask, taking up to sixteen on the right. These
are case-folded tokens, including punctuation. The scan has no sampling cap. It
can flag ordinary expressions as well as repeated prose.

| Sample   | Match | Prompts | Switches | Wins | Losses | Gain | Alphabetic gain |
| -------- | ----- | ------: | -------: | ---: | -----: | ---: | --------------: |
| Starts   | Yes   |   1,998 |      242 |   70 |     11 |  +59 |             +55 |
| Starts   | No    |  46,353 |    2,489 |  356 |    257 |  +99 |             +73 |
| Interior | Yes   |     664 |      116 |   40 |      2 |  +38 |             +34 |
| Interior | No    |  25,063 |    1,463 |  177 |    110 |  +67 |             +54 |
| Wiki     | Yes   |     346 |       34 |   17 |      0 |  +17 |             +12 |
| Wiki     | No    |   8,614 |      215 |   22 |     22 |    0 |               0 |

Outside the matches the net gains were **99, 67 and 0** respectively. Some
prompts leave too little right context to detect a repetition. Requiring at
least four available right tokens as well leaves gains of 65, 47 and 0. Every
Wiki win in the flagged set had a training match with the same middle token too.
Eight of those wins had at least sixteen matching surrounding tokens. The
[sensitivity table](passages.tsv) includes the stricter cutoffs and a check
requiring four matches on each side. The exact result depends on the cutoff.
Counting only passages with at least sixteen matching tokens leaves Wiki ahead
by nine on the rest. The table labels the main screen `match8` and its
complement `clear8`. The `_with4` restriction requires four available right
tokens. Only the diagnostic `identical8` also checks the masked answer. This
check never determines which training paragraphs we withdraw.

For example, in Wiki article `test00007`, veto changed **was** to **in**. The
16-token prompt was unseen. Training paragraph 380205 in article `train12574`,
one of the two supporting witnesses, already contained its last 15 tokens, the
answer **in** and all 16 following tokens we checked.

### Withholding the sources

We also kept **all** test prompts and removed whole training paragraphs. Any
match of at least eight surrounding tokens qualified a paragraph for withdrawal,
even if the middle token differed or the two initial guesses agreed. We used one
fixed list for both PG-19 sets (39,577 of 37,304,246 training paragraphs) and
another for Wiki (1,752 of 860,942). Both methods drew from the original
witnesses with those paragraphs removed. We left the original sampling cap in
place and added no replacement witnesses. This measures withdrawal from a fixed
index. Rebuilding the index after removing those paragraphs could change the
sample.

A control removes the same amount of evidence at other locations. For each
prompt, group the sampled paragraphs by the list of their local alignment
scores, sorted to preserve repeated occurrences. Within each group, in order of
first retrieval, shift the removal marks halfway around the list, rounding down.
This preserves the number of paragraphs and matching positions removed for that
prompt. Some marks can still fall on the original paragraphs.

| Sample   | Withheld matches, local → veto | Wins / losses | Net gain | Shifted removal, local → veto | Net gain |
| -------- | ------------------------------ | ------------: | -------: | ----------------------------- | -------: |
| Starts   | 12,714 → 12,837                |     394 / 271 |     +123 | 12,746 → 12,905               |     +159 |
| Interior | 6,226 → 6,320                  |     212 / 118 |      +94 | 6,225 → 6,332                 |     +107 |
| Wiki     | 2,118 → 2,118                  |       24 / 24 |        0 | 2,137 → 2,156                 |      +19 |

The two removals left the same number of answers on each set. Withholding the
matching sources left alphabetic gains of 99, 77 and −1. This replay includes
flagged prompts whose shorter Collections can still have witnesses elsewhere.
**Both PG-19 comparisons retained a small gain.** On Wiki the methods tied when
we excluded the matching prompts and again when we withheld the matching
sources. This limits the evidence for transfer across corpora.

## What if we count every occurrence?

We [removed the sampling limit](exhaustive/README.md) at all three local widths
and recomputed every choice. Veto gained 180 hits over the local rule on Starts,
144 on Interior and 24 on Wiki. After excluding flagged prompts the gains were
105, 99 and 1. Always following the longest qualifying extension now trails veto
by 141 hits on Starts but leads it by five on Interior and one on Wiki.

## Reproduce

[Prepare PG-19 and WikiText-103](../corpus/README.md) and build the
[two training indexes](../completion/README.md#try-it). Run from the repository
root with Python 3.12 or newer. Only the unit tests can run without the data.

```sh
python3 -m unittest ai.training.long_origins.test_origins
for sample in dev starts interior wiki; do
  python3 -m ai.training.long_origins.study "$sample"
done
python3 -m ai.training.long_origins.audit
python3 -m ai.training.long_origins.passages
```

The study writes detailed counts and case traces under
`tmp/symbols/long_origins/`. Read the last two pipe-separated fields in a
decision as the extra distances from zero and up to two example paragraph
numbers. The audit writes the main totals and document counts. The passage check
writes the sensitivity table. In [results.tsv](results.tsv), `docs` adds the
two-document requirement only at width three, `block` requires at least two
additional consecutive positions, and `both` applies `block` and `veto`
together.
