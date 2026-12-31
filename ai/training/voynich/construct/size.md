# What would we recover from this much English?

[Overview](README.md) · [What we planned](size_plan.md) ·
[Sources and sentence control](english/README.md) · [Reproduction](reproduce.md)

**If we knew as little about English as we do about Voynich, this test would
miss nearly every complete English line too.** It would find many useful
relationships inside words. It would even reconstruct quite a few words from
their letters. Failure to complete a line gives little evidence about whether
the text has a grammar.

The clearest difference concerns the space between words. The signs on either
side carry more evidence of which word goes first in Voynich. Yet once the
spaces are erased, the Voynich vocabulary offers enormously more ways to put
them back.

A [direct test of local rules](english/constraints.md) found that the system can
recover the English `a/an` distinction at this size. It struggles to determine
which noun controls a verb.

## What was held equal?

We used five nonoverlapping sets of 100 documents each from Brown. Each sample
has **35,069 words**, matching the manuscript folio by folio, line by line and
fold by fold. The 4,130 line lengths, training word counts and number of test
prompts match exactly. Each experiment learns from the other documents of its
own sample. The ranges below give the smallest and largest of five results. They
describe these texts only.

Cutting English to length can put a sentence boundary in the middle of a row. We
also [kept English sentence boundaries](english/README.md) on the same excerpts,
shortening the last sentence as necessary. These longer rows were at least as
difficult to finish. Alphabet, genre, word length, transcription conventions and
vocabulary remain different.

## Where do completions fail?

Give the same [continuation engine](engines.md#what-follows-a-prefix) the first
five words of each line that continues. Give partial credit for ties on the
sixth word. For a complete ending, require the engine's displayed choice at
every step, including the stop. In the first comparison we also try the most
frequent training word without looking at the prefix. This control always
proposes a word. The other rules can propose End.

| On 3,348 nonempty continuations                              | Voynich | Equal-size English |
| ------------------------------------------------------------ | ------: | -----------------: |
| Actual next word occurred in training                        |   2,868 |        2,717–2,794 |
| It followed the fifth word at least once                     |     713 |            933–978 |
| Next word by most frequent training word                     |   2.45% |         6.81–7.77% |
| Next word by the last word alone                             |   1.76% |         5.83–7.78% |
| Next word by aligning the earlier words for repeated support |   1.68% |         5.67–7.45% |
| Complete endings correct                                     |       1 |                2–4 |
| Complete endings of two or more words correct                |       0 |                  0 |

The repeated alignment scored below the common-word comparison for Voynich and
all five matched English samples. The last word by itself was also stronger than
that alignment on all six texts. [Voynich](results/existing-continuation.tsv) ·
[English](results/scale-continuation.tsv) · [Controls](results/tails.tsv)

### Could the engine have made the right choice?

There were 331 one-word endings and 3,017 longer endings per sample. For the
longer ones, **give the engine perfect choices** of how far away End is and
which of its supported words to take. Count how many true endings it could
possibly reach. Each row below adds a requirement.

| Longer endings still possible                       | Voynich | Equal-size English |
| --------------------------------------------------- | ------: | -----------------: |
| Fifth word and all remaining words available        |   1,273 |        1,002–1,092 |
| Each successive contact observed, through End       |      47 |              44–63 |
| Each word also seen at its actual distance from End |      41 |              35–52 |
| First contact witnessed at the required distance    |      22 |              13–29 |
| Every contact witnessed at its required distance    |       4 |               3–13 |
| Each later witness also contains the preceding word |   **0** |            **1–3** |

That last requirement is the original pair walk. At the matched size, every
reachable English ending of this length had already been seen with its fifth
word immediately before it. The walk cannot recover any of the other endings
however well it chooses among witnesses. Even among the shorter Voynich endings,
it could reach only 20 of 331. It selected one. Those 20 expose a second problem
of choosing what to say once a placement exists. [Witness audit](tails.py) ·
[Counts](results/tails.tsv)

This distinction matters for improving the system. Relaxing a requirement may
admit more targets. The [recursion results](engines.md#realign-the-origins) show
why we must also measure the additional choices that creates.

## Can the same engine finish a word?

Use each previously unseen alphabetic spelling once per fold. Give five letters
and require at least one more. This gives 3,808 Voynich and 3,633–3,863 English
examples.

| Result                                                | Voynich | Equal-size English |
| ----------------------------------------------------- | ------: | -----------------: |
| Next letter from the last letter                      |  28.99% |       16.83–17.90% |
| From the two nearest letters                          |  33.61% |       24.20–26.64% |
| From repeated alignment of the prefix                 |  32.15% |       33.57–33.78% |
| Same, reversing the first three letters of the prompt |  30.37% |       20.25–21.14% |
| Complete ending recovered                             |  10.85% |         5.23–6.41% |

The first three letters have much more influence on the English result. Voynich
gives a strikingly good answer from the last two alone. This can reflect how the
transcription represents signs. We have no independent reading to identify what
the word parts stand for.

## Writing and ordering

For each [unprompted construction](writing.md) we compare the first 1,000
proposals per withheld group. Each entry counts different new outputs confirmed
in the held text, out of 5,000 per sample. Multiple occurrences and multiple
derivations of one output within a group count once.

| What was proposed                             | Voynich | Equal-size English |
| --------------------------------------------- | ------: | -----------------: |
| Spelling by part frequencies                  |     148 |              35–45 |
| Spelling by exchange                          |     497 |            197–224 |
| Exchange with all positions and local triples |     537 |            207–224 |
| Pair by exchange                              |     634 |            369–421 |
| Triple joining two observed pairs             |     127 |            111–146 |
| Triple requiring one proposed pair            |      45 |              38–51 |
| Triple requiring two proposed pairs           |       8 |                0–4 |

An [ordinary letter chain](writing.md#does-an-ordinary-letter-chain-do-as-well)
reverses the advantage. It confirmed 693 Voynich spellings and 108–135 English
ones, so it beats the exchange on Voynich and loses to it on English.

At ten times the spelling budget the strict rule confirmed 2,044 Voynich forms
and 753–825 English ones. The numbers of new target forms were 5,204 and
4,643–4,852 respectively. Some generated forms may be acceptable without ever
appearing in the sample. Also, frequent pairs can be easy to hit even in
[rearranged lines](writing.md#joining-larger-collections).
[English lists](results/matched-open.tsv) · [Voynich lists](results/open.tsv)

When we give the letters in an unordered bag, the relative advantage changes.
The [original solver](engines.md#recovering-a-mass-from-its-parts) found the
sole correct spelling for 39.09% of 3,428 eligible Voynich bags and 42.74–46.09%
of 4,445–4,654 English bags. The letter inventories themselves differ.
[English letter tests](results/matched-letters.tsv)

For [isolated pairs](order.md), neither order occurred in training. Score the
comparison of the two exposed signs on each side, giving ties half a point. With
both words known, Voynich gave 60.48% on 14,897 placements and English
53.78–54.27% on 11,322–11,683. With at least one word unseen, the figures were
60.59% and 54.39–55.46%. [English pair tests](results/matched-orient.tsv)

Given **all** the words, divide one point among the orders tied for first. The
population is 1,616 Voynich and 1,666–1,669 English bags of four to eight
alphabetic words, excluding training copies in any order.

| Ordering evidence                                    | Voynich | Equal-size English |
| ---------------------------------------------------- | ------: | -----------------: |
| Uniform order                                        |   0.83% |         0.82–0.83% |
| Normalized whole-word contacts                       |   2.91% |         3.19–4.77% |
| Normalized two-sign contacts                         |   5.03% |         2.19–2.88% |
| Excess over rearrangements plus whole words and ends |   5.64% |         1.87–2.36% |

Opening the words to compare their edges helps on Voynich. On every English
sample, whole-word contacts alone did better than those projected contacts.
[English orders](results/matched-order.tsv) ·
[Voynich orders](results/existing-order.tsv)

## How ambiguous are the spaces?

Remove spaces from the **test** lines, holding the signs in order. Give the
program no word count. First allow just words observed on other folios.

| Among 4,130 lines                                             | Voynich | Equal-size English |
| ------------------------------------------------------------- | ------: | -----------------: |
| All words available                                           |   1,197 |          961–1,058 |
| Correct division the only one possible                        |       0 |             62–420 |
| All words available and at least a million divisions possible |     594 |                  0 |
| Correct division the sole winner by two-sign contacts         |     359 |            882–999 |
| Sole wins as a share of lines with all words available        |   30.0% |         91.8–95.3% |

Some English lines allow no division at all with the known vocabulary. Others
can be divided with little uncertainty. This helps explain how a system can win
on complete English lines and recover fewer individual words.
[Ambiguity by vocabulary](results/ambiguity.tsv) ·
[Effect of short words](spaces.md#how-many-alternatives-were-there)

Adding 10,000 strict spelling proposals raises Voynich to 437 complete lines,
English to 929–1,044. An
[ordinary sign chain](spaces.md#ordinary-methods-do-better) recovers 1,205 and
2,441–2,563, so these figures describe our divider and not the limit of what the
signs reveal. At the same budget the frequency proposals give 413 and 604–690.
When scoring individual word intervals, the strict inventory gives 57.35% word
F1 on Voynich and 56.04–62.20% on English.
[English divisions](results/matched-division.tsv) ·
[Voynich divisions](results/benefit.tsv)

In a [follow-up test](spaces.md#what-if-we-apply-the-restriction-to-every-line)
we kept the strict inventory and removed one-sign words from every proposed
division. Complete recoveries rose to 659 on Voynich and fell to 804–892 on
English. Word F1 rose to 60.33% on Voynich and fell to 45.74–48.94% on English.
The original observations still include every word.
[Length restrictions](results/minimum.tsv)

Erase spaces in **both training and test** and apply the original
[space finder](spaces.md#no-spaces-anywhere) to ASCII letters. The Books width
of 11 gives 61.46–63.72% word F1 for matched English and 0.19% for Voynich. A
width of eight gives 49.42–50.51% and 54.42% respectively. We discovered the
latter setting by inspecting Voynich results. Both sample size and symbol
inventory can change how many different Masses occupy a column. A single
absolute threshold transferred poorly here.
[English sweep](results/matched-sweep.tsv) · [Voynich sweep](results/sweep.tsv)

## Does additional text help?

Keep each test group fixed. Increase the number of training folio groups in four
nested orders. Take the same groups in the English samples. The spelling column
always uses the words absent even from the largest training set, so the question
stays fixed. A spelling or line passes if every pair of positions, including the
boundaries, has a witness at the right distance. Separate witnesses can supply
different pairs.

| Mean training words per fold | Test words known, Voynich | Same, English | New spellings admitted, Voynich | Same, English | Lines admitted of 4,045, Voynich | Same, English |
| ---------------------------: | ------------------------: | ------------: | ------------------------------: | ------------: | -------------------------------: | ------------: |
|                        4,144 |                    70.50% |        64.31% |                          70.44% |        62.10% |                                0 |          0.75 |
|                        7,573 |                    76.08% |        70.39% |                          80.08% |        74.49% |                             0.25 |          1.95 |
|                       14,304 |                    80.50% |        76.39% |                          86.52% |        83.33% |                             1.25 |          4.20 |
|                       21,607 |                    83.11% |        80.16% |                          90.21% |        87.74% |                             1.50 |          6.15 |
|                       24,964 |                    83.85% |        81.36% |                          91.18% |        89.02% |                                2 |          7.00 |
|                       28,055 |                    84.41% |        82.29% |                          91.72% |        89.92% |                                2 |          7.60 |

Entries are means over orders and, for English, samples. We sum held counts
within a sample before computing rates. These nested runs share observations.
The last step adds vocabulary and spellings, with no further Voynich lines
passing all constraints. [Growth counts](results/growth.tsv)

### A larger English check

After the matched tests, add the four other samples to each English training
set, keeping the held documents out. This gives about **168,331 training words**
per fold, six times as many as before. Training sets now overlap across samples.
Exclude any complete line that now occurs in training from the novelty check.
That leaves 4,044–4,045 lines.

- Entirely familiar vocabulary rose from 902–1,003 to 2,287–2,379 lines. All
  adjacent pairs were now available on 109–153, up from 29–39.
- The full word matrix admitted 25–39 new lines, up from 4–10. **Still none of
  2,680 lines of eight words or more passed.**
- Repeated alignment earned 7.42–8.61% on the next word. It recovered 1–5 entire
  endings per sample. Every success was one word. The pair walk had the
  witnesses for 5–12 longer endings per sample, all already observed as endings.

[Word coverage](results/scale.tsv) ·
[Continuations](results/scale-continuation.tsv) · [Witnesses](results/tails.tsv)

The sample is small enough to limit both experiments. The exact requirements
also matter. We cannot infer how much more manuscript text would suffice,
whether more text alone would ever suffice, or how often an unrecorded
continuation would be meaningful. What we can distinguish is a failure to supply
any possible path, a failure to select an available path and a lack of
independent evidence about Meaning.
