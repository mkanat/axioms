# Checking the results on two uses

The [study](README.md) uses the paper's
[alignment by Mass](../../../../symbols.md#alignment-by-mass),
[alignment by Meaning](../../../../symbols.md#alignment-by-meaning) and
[combined matrices](../../../../symbols.md#4-combining-the-matrices). Here are
the experimental choices and how to replay them.

## Separation of observations and checks

1. Earlier position studies had already generated all the competing
   [nominations](../before.sha256). We had seen word-level dictionary results
   for many of these pairs and the approximate inventory of available examples.
   The [plan](plan.md), [selection of partners](propose.py), training and
   overlap rules were [fixed](before.sha256) before reading example text or
   inspecting the new outcomes. There were
   [149,956 distinct directed proposals for 9,078 spellings](tables/inventory.txt).
2. [The table](table.sha256) was built for **all** alphabetic PG-19 training
   origins before reading the dictionary examples. The original books had
   2,379,580,332 token positions. The title screen removed 210 books and
   46,712,926 positions. Of the remainder, 1,897,018,719 were alphabetic. The
   per-spelling cap gave [506,535,052 rows](tables/training.txt). The rule
   samples in book order. Book order does not identify publication dates.
   Neighboring passages, editions or writers can be related.
3. [The eligibility code](eligibility.sha256) checks one highlighted occurrence
   and its actual token boundaries. We require an exact spelling after case
   folding. Each example has at least two alphabetic observations within six
   places and at least four in all. Omit any named partner occurring anywhere in
   either example. We use distinct gloss lists solely to require a different
   recorded reading in the same entry. Editorial distinctions can be finer than
   what sentence usage reveals. The highlighted token can still be an incorrect
   choice by an editor or extractor.
4. [The initial inventory](tables/cases.txt) covers potentially usable texts for
   at least one of the three questions. Arithmetic on the
   [overlap checks](tables/assign.txt) is per text, before choosing pairs. Among
   11,786 unreferenced examples, 2,835 matched a training book and 903 matched a
   prior training row. The searches overlapped on 628 examples, leaving 8,676.
   Among 18,517 marked quotations, 10,785 matched a book and 981 matched a prior
   row, with 912 in both. This left 7,663 quotations. Reference strings must
   differ in a pair of quotations. We cannot assure different authors or works,
   nor that an example with no extracted reference is an editor's original
   sentence.
5. [Anonymous requests](questions.sha256) represent each case and all of its
   alternatives. The [scorer](compare.cpp) uses numeric word IDs, visible
   offsets and an optional x to omit from training neighborhoods for one check.
   The two-partner question gives each of y and z to both contexts. The open
   prefix requests have **six zeroes** where future tokens would go. The program
   rejects future tokens, future mask bits or a reference to an omitted x on
   such requests. Open offers for each possible origin are collected before
   choosing which origin to use.
6. [Predictions](predictions.sha256) include positions, following words through
   fifth place including ties, and the prefix-only selections. Both questions
   about usage were then evaluated. We added the [exchange check](cross.md)
   before evaluating any predicted continuation against its answer.
   [Tabulation](statistics.sha256) leaves the choices fixed. The two examples
   described on the main page were selected after scoring and have their own
   [source trace](illustrate.py).

## Reading the tables

Each C++ table row holds twelve native unsigned 32-bit IDs, at −6 through −1,
then +1 through +6. Zero pads the paragraph boundaries. The native unsigned
64-bit array `records.bin` contains the start of each spelling's rows plus the
final end. Use the PG-19 vocabulary ID as its subscript. `exposure.bin` contains
counts before the cap, including punctuation. A position (w,d) supports a new
origin y if an observation has w at d from y. For the joint rule count unordered
**pairs of columns**. The two signed positions must both be supported in the
same row of the book table. A case with n visible words contributes n(n−1)/2
possible pairs, even if some words repeat. Divide the number supported by this
count for each example separately.

If the measured fraction for A and y is S(A,y), the two-partner question
compares S(A,y) + S(B,z) with S(A,z) + S(B,y). Each example and each partner
gets used once on each side. The single-partner question compares S(A,y) with
S(B,y). The alternative partner in that test comes from the original
nominations, closest in book count after removing x, y and words in the
examples. We did not require that it have or lack any semantic relationship.

In [the assignment table](tables/support.txt) the `joint` and `single` rows use
exact offsets. The `mirror` rows reverse the signs. The `any` rows allow the
same words in any positions of the twelve-column neighborhood. Even here a
repeated word needs two witnesses in one neighborhood to satisfy a pair. The
`omit` rows discard every row around the candidate containing x. The `small`
rows use 4,096 observations per spelling within the `large` sample. They take a
midpoint in each of 4,096 equal portions of the stored rows.

For one proposed partner, `literal` or `control` score the same question using x
or the matched alternative in place of y. The `vs` rows ask whether the
advantage for the linked usage is **larger** with y. In all tables
`joint_better` and `joint_worse` count spelling-level differences in favor of
and against the signed joint decision. A tie to a win is an improvement, as is a
loss to a tie. `joint_gain` and `joint_drop` count only outright reversals.

| Panel                              | Extra condition                                                                          |
| ---------------------------------- | ---------------------------------------------------------------------------------------- |
| strict                             | Neither text matches even four consecutive alphabetic tokens including x                 |
| case                               | The two highlighted substrings match the exact spelling, including case                  |
| marked_text                        | Exact template and highlight agreement for both examples                                 |
| marked_link                        | Plain synonym argument in source markup for each positive direction                      |
| omit_frequent                      | The head and partners are outside the twenty most frequent alphabetic origins            |
| apart                              | Head differs in spelling from each named partner under the [earlier test](../details.md) |
| disjoint                           | Greedy hash order within source and question, reusing no head, partner or alternative    |
| large                              | All origins have at least 4,096 observations                                             |
| same_band                          | Partners have counts in the same power-of-two band                                       |
| control                            | A nearest-count alternative is available for the discovered partner                      |
| proposed_0, proposed_1, proposed_2 | None, one or both named choices had prior nominations                                    |
| frame                              | A positive partner had a nomination from the original open Frame search                  |

For the [continuations](tables/complete.txt), `origin` uses observed following
words at +1. `previous` first requires the visible token at −1 including
punctuation. If this gives no alphabetic word immediately after the origin, use
all its observed alphabetic followers. `restricted` counts how often that extra
condition was used. A missing offer gives zero credit, including in the full
denominator. The `selected` rule chooses the highest joint agreement on the
left, breaking ties by single positions. When fewer than two are visible, the
joint support is zero. Counts and fractions give the same ordering within a
prefix. All ties in the choice of origin share credit equally. `all` gives each
of the original candidates equal weight. The two replacement rules average over
five complete lists of replacements. A tie for the last offered word divides the
remaining places between the tied candidates. Thus even top-one counts can be
fractional.

Each spelling gets two predictions. `selected_wins`, `ties` and
`selected_losses` compare the selected partners with the row's rule after adding
these two scores. `selected_only` is the selected partner's total credit where
the comparison got none. `other_only` reverses this calculation. The `changed`
panel keeps only spellings with different candidate selections in the two uses.
`different` requires different following words. `named` requires at least one of
the two senses to name one of the proposed partners. These subsets are for
evaluation only. No result is a general accuracy estimate for English and none
establishes the truth of a dictionary label. The panels share observations and
can be quite small.

## Reproduce

Use Python 3.12 or later and a C++20 compiler named `g++`. Prepare the
[earlier studies](../details.md), the
[English entries and their markup](../../../corpus/entries/markup/README.md),
the full PG-19 index and [the title exclusions](../../opposites/screen.py)
first. The table build uses about 27 GB of temporary space including the final
24.3 GB table. An existing table can be reused after checking its digest.
Commands run from the repository root. Raw excerpts and per-example keys stay
under ignored `tmp/`.

```sh
set -eo pipefail
P=ai/training/lexicon/observations/senses
O=tmp/symbols/lexicon/observations/senses
M=ai.training.lexicon.observations.senses
mkdir -p "$O"
python3 -m unittest "$M.test_senses"
python3 -m "$M.propose" | tee "$O/inventory.txt"
python3 -m "$M.training" | tee "$O/training.txt"
sha256sum -c "$P/before.sha256" "$P/table.sha256" "$P/eligibility.sha256"
python3 -m "$M.cases" | tee "$O/cases.txt"
python3 -m "$M.screen" "$O/examples.tsv" | tee "$O/screen.txt"
cmp "$O/train/exposure.bin" "$O/exposure.bin"
python3 -m "$M.assign" | tee "$O/assign.txt"
python3 -m "$M.questions" | tee "$O/questions.txt"
python3 -m "$M.pools" | tee "$O/pools.txt"
sha256sum -c "$P/questions.sha256"
python3 -m "$M.decide" | tee "$O/decide.txt"
sha256sum -c "$P/predictions.sha256" "$P/statistics.sha256"
python3 -m "$M.support" > "$O/support.txt"
python3 -m "$M.complete" > "$O/complete.txt"
python3 -m "$M.verify" | tee "$O/verify.txt"
sha256sum -c "$P/results.sha256"
python3 -m "$M.illustrate" > "$O/illustrations.txt"
for f in "$P"/tables/*.txt
do
  cmp "$f" "$O/${f##*/}"
done
```

[The independent verification](tables/verify.txt) sampled 2,132 positions across
80 spellings and recomputed the retained book positions directly from the old
index. It rechecked 93 requests over 966,221 observations using
[ordinary sets and explicit pairs](oracle.py), including following words and
ties for the prefix cases. It also reconstructed every request for all 3,290
prefixes after removing the future text and independently recounted every
principal assignment.

We used Python 3.14.11 for the original run. A replay on Python 3.12.13
reproduced the alphabetic vocabulary flags, both example inventories from the
source entries, and all four score tables here and in the
[follow-ups](further.md) byte for byte. The replay reused the book table and the
recorded predictions.
