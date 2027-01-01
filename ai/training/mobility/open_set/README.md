# How many words with similar Mobility fit grammatically?

**On Brown, about three in four words added by Similarity were grammatical.**
The estimated count was 33,619 of 44,882 inferred candidates (74.9%). The 20,935
directly witnessed candidates scored 84.5%. Taking both together gave about
51,310 grammatical choices among 65,817 candidates (78.0%). Only 578 of those
candidates were the author's word. These choices covered **1,289 of 4,194
gaps**. A known example is required to expand a set, so expansion adds variety
at the same gaps.

## How much evidence is enough?

We set a provisional target of 90% grammatical candidates with a one-sided 95%
lower sampling bound of at least 90%, covering at least 100 gaps and ten
documents in **each** of two disjoint test halves. No original rule cleared this
bar. The percentage depends on what evidence we require and which gaps we try.
There was no general corpus-size cutoff.

| Training words  | Gaps with examples | Direct candidates | Grammatical | Added by Similarity | Grammatical | Combined |
| --------------- | -----------------: | ----------------: | ----------: | ------------------: | ----------: | -------: |
| Brown 35,155    |                121 |               357 |       88.1% |                 275 |       69.8% |    80.1% |
| Brown 175,353   |                512 |             3,512 |       87.4% |               5,959 |       73.3% |    78.5% |
| Brown 777,217   |              1,289 |            20,935 |       84.5% |              44,882 |       74.9% |    78.0% |
| Books 1,000,030 |              1,132 |            27,702 |       85.4% |              43,390 |       69.1% |    75.4% |
| Books 5,000,006 |              1,871 |           112,158 |       85.6% |             196,440 |       59.1% |    68.8% |

The five-million-word result is particularly sensitive to the test documents.
The inferred words scored 48.5% in one half and 71.7% in the other. Even
removing the ten largest sets left the inferred estimate at 58.3%. Larger
corpora supply many more ways to align words, including alignments that fail in
the surrounding sentence. These results do not establish that a particular word
gets worse with more evidence.

| Evidence for a candidate       | Brown gaps | Brown grammatical | Five-million-word gaps | Books grammatical |
| ------------------------------ | ---------: | ----------------: | ---------------------: | ----------------: |
| Any four signed matches        |      2,849 |             75.3% |                  3,060 |             68.0% |
| Immediate frame in ≥1 document |      1,289 |             84.5% |                  1,871 |             85.6% |
| ≥2 documents                   |        833 |             86.4% |                  1,461 |             87.3% |
| ≥5 documents                   |        478 |             86.6% |                  1,030 |             87.7% |
| ≥10 documents                  |        305 |             89.3% |                    777 |             87.8% |
| All four positions together    |        173 |             94.0% |                    258 |             90.5% |

More shared frames between words also gave mixed results. Comparing one to four
shared frames with five or more gave 65.2% versus 75.6% on Brown and 70.1%
versus 59.1% on five million book words. On the latter, 195,684 of 196,440
additions already met the higher threshold.

## Why check entire sets?

In the book run, one gap alone admitted 8,371 words at the four signed
positions. Ten gaps supplied 5,152 of the 6,849 complete-window candidates.
Removing those ten raised estimated complete-window precision from 90.5% to
95.2%. This motivated a separate full review of narrower sets.

### Every candidate in narrower sets

The [follow-up](census.tsv) kept a gap only if **one to 50** different words had
appeared with all four visible positions together. No limit was placed on the
number of times a word could occur. A set of 51 was skipped entirely. We picked
50 after inspecting coverage, before obtaining the new votes. This is an
exploratory result on the same test documents. These candidates all have direct
witnesses. This cannot certify the extra words introduced by Similarity.

| Training words  | Gaps covered | All choices passed | Grammatical candidates |  Rate |
| --------------- | -----------: | -----------------: | ---------------------: | ----: |
| Brown 35,155    |           24 |                 22 |                73 / 76 | 96.1% |
| Brown 175,353   |           63 |                 60 |              278 / 297 | 93.6% |
| Brown 777,217   |          164 |                158 |              544 / 555 | 98.0% |
| Books 1,000,030 |          122 |                115 |              422 / 443 | 95.3% |
| Books 5,000,006 |          242 |                216 |          1,145 / 1,197 | 95.7% |

On five million book words we found 87 originals, 1,058 grammatical
alternatives, 50 failures and two uncertain cases. Excluding every original
gives **1,058 / 1,110 (95.3%)**. The two halves passed 670 of 709 and 475 of 488
choices, covering 139 and 103 gaps respectively across 26 documents apiece. This
is the only size meeting our coverage requirement for this follow-up. **3,952
gaps were unanswered.** The favorable rates even at small sizes suggest that the
amount of data principally limits how often this check is available. No minimum
training size follows from these runs.

At gap 3727, the sentence was “he wasn't going to allow ___ to be led meekly to
the slaughter.” The complete set was `him`, `himself`, `statements` and
`themselves`. The first three passed. The last lacked the needed plural
antecedent. At gap 4531, `of a ___ day .` admitted `distant`, `later`, `tiring`
and `working`. All passed in context. None was the source word.

The [complete membership table](members.tsv) lists every included word and
grade. E means exact. We reused identical displays from the first review. Seven
more Sol agents supplied two readings per [new display](cvotes.tsv), including
one reader who finished a partial packet. The lead reviewed 21 splits among
1,199 new displays. Full enumeration removes review sampling error for these
sets. Uncertainty about judgments and other texts remains.

## How a word enters the set

Follow the
[position matrix](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
and the [earlier open intersection](../README.md). Use every training word, with
case folded. Punctuation can occupy an origin. For each Brown test gap with two
positions available on each side, ask which alphabetic words have all four
signed relationships. Each relationship may come from a different row. Every
pair of survivors thus shares four observed positions. We never give the system
a list containing the original or use a top-k limit.

For example, suppose the visible text is `we saw ___ near town`. To qualify, a
word must have been seen two places after `we`, one after `saw`, one before
`near` and two before `town`. Among those words, take every one observed in
`saw ___ near` as a direct example. A different qualifying word can enter by
Similarity if it and any direct example both occupied another position such as
`a ___ ran`. This is a comparison between words. The supporting frame can come
from different sentences for each word. One frame shared with several examples
counts once. The frame examples here illustrate the rule.

The expanded set is the union of direct and inferred words. With no direct
examples there is nothing to expand. We also count distinct documents showing
the immediate frame with the candidate and separately check for a witness to the
complete five-token window. These are alternative ways of restricting the pool.
An observed window may be part of a different grammatical construction in
another sentence.

## How to read the evidence

[Plan](plan.md) · [All outcomes](results.tsv) ·
[Concentration check](sensitivity.tsv) · [Grammar rubric](rubric.md) ·
[Sample](draw.tsv) · [Decisions](votes.tsv)

The unit is a distinct word in one gap at one training size. A gap with 300
words contributes 300 candidates. Coverage counts that gap once. Subtract
coverage from 4,194 for the number left empty. A grammatical word missing from
the set is possible. The exact column counts gaps where the set contains the
author's word, so its complement counts at least one known omission per such
gap.

We used the same held Brown documents throughout, divided by document into two
halves. The three Brown training sizes are nested, as are the two book prefixes.
The books change genre, row boundaries and document lengths. The smaller Brown
sizes use corpus order, so topic changes with size too. The
[sizes file](sizes.txt) gives alphabetic words, documents touched, vocabulary
and excluded equal rows. Every size stops after a complete row.

Exact matches pass automatically under the [grammar criteria](../../goals.md).
We enumerated all sets and drew nonexact candidates separately by size, test
half and evidence band. For each band we multiply the fraction accepted in the
draw by the total number of nonexact candidates in that band. Sum those
estimates and add the known exact count. F and U are estimated grammar failures
and uncertainties and both earn zero. The alternative column drops originals
from both numerator and denominator. The initial draw of 5,955 cases produced
5,466 distinct displays. The twelve Sol readers worked in pairs and agreed on
5,179. After adjudicating 287 disagreements, 4,212 displays passed, 1,241 failed
and 13 remained uncertain. The raw percentages differ from the estimates because
of sampling. They saw the complete line with the proposed word marked and no
source answer or method. The lead independently read disagreements. Shared
errors can remain.

The lower column is a conservative one-sided 95% lower bound on grammatical
percentage for that row. Treating digest order as random, we invert the exact
hypergeometric tail for each incompletely sampled band and divide the error
allowance between those bands. Census bands need no allowance. This covers
review sampling only. It does not cover reader errors, extrapolation to new
texts or choosing among many rules after inspection. In the later concentration
check, low and high differ only if deleting the ten largest sets left a nonempty
band with no sampled item. They are not confidence limits.

## Reproduction

Prepare Brown and PG-19 with the [corpus tools](../../corpus/README.md). Run
from the repository root.

```sh
python3 -m ai.training.mobility.open_set.generate
python3 -m ai.training.mobility.open_set.sample
python3 -m ai.training.mobility.open_set.score
python3 -m ai.training.mobility.open_set.sensitivity
python3 -m ai.training.mobility.open_set.census report
python3 -m unittest ai.training.mobility.open_set.test_open
```

[Generation](generate.py) writes the complete sets under `tmp/openmob`. Each TSV
row gives the zero-based Brown test gap number, proposed word, document count
for the immediate frame, shared frame count capped at five (−1 when
inapplicable), and a full-window indicator. [Sampling](sample.py) regenerates
the draw and six blinded packets. The first digit of a vote's item identifies
the packet and the next three give its zero-based line. [Scoring](score.py) and
the [sensitivity calculation](sensitivity.py) use the saved votes.
[Collection](review.py) is only for a fresh reading with new ballots and lead
decisions.

The [follow-up](census.py) uses the same complete candidate files and both sets
of saved votes. Running it without arguments prepares the three new review
packets. Its `collect` mode is for fresh ballots only.
