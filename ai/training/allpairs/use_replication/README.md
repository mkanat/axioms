# Do shared witnesses distinguish uses across thousands of spellings?

**The advantage over global pair counts did not replicate.** In
[an earlier test](../uses/README.md) on 11 selected spellings, cue words sharing
a particular occurrence of the spelling scored 75.78%, against 72.44% for cue
words found near each other anywhere. We kept the same 596,602,881 training
tokens and compared 4,594 other spellings, with four separately selected
evaluation passages per spelling. The passages come from a different kind of
text and use different distinctions between readings.

| Reserved test    | Spellings | Comparisons | Global counts | Witness | Witness ties | Paired difference in points |
| ---------------- | --------: | ----------: | ------------: | ------: | -----------: | --------------------------: |
| Usage examples   |       455 |       3,640 |        55.74% |  55.05% |       26.04% |                −0.69 ± 1.98 |
| Cited quotations |     4,139 |      33,112 |        54.82% |  51.05% |       63.36% |                −3.77 ± 0.62 |

With ties worth half, witness improved on 702 example comparisons and lost
on 788. By spelling it won 156 and lost 177. For quotations these counts were
11,265 and 13,525 comparisons, or 1,117 and 1,736 spellings. Shuffling the
training witnesses within each signed position gave 49.45% and 49.79%. Using
only the sizes of their sets gave 49.74% and 50.15%. Counting distinct observed
signed distances between the two cue words anywhere gave 53.39% and 52.27%.
Matching literal words always tied after redaction.

The ± values give 1.96 sample standard errors of the paired **per-spelling**
differences. This describes variation under a working assumption of independent
spellings, with each spelling receiving equal weight. Spellings may share
authors, templates or topics. The eight comparisons per spelling reuse the same
four passages. The intervals do not account for systematic selection or errors
in the evaluation source.

## How much evidence did each spelling have?

| Restriction                                 | Example spellings | Witness minus global counts | Quotation spellings | Witness minus global counts |
| ------------------------------------------- | ----------------: | --------------------------: | ------------------: | --------------------------: |
| 0 training abstracts                        |                 4 |              −18.75 ± 25.50 |               1,263 |                −4.64 ± 0.88 |
| 1–99                                        |                24 |                −9.38 ± 7.07 |               1,298 |                −4.63 ± 1.04 |
| 100–999                                     |                74 |                −2.53 ± 4.99 |                 725 |                −3.76 ± 1.85 |
| 1,000–9,999                                 |               113 |                −0.50 ± 4.16 |                 554 |                −0.88 ± 2.01 |
| 10,000 or more                              |               240 |                +0.96 ± 2.66 |                 299 |                −1.80 ± 2.20 |
| Both methods have support on every question |               183 |                +2.46 ± 3.06 |                 648 |                −0.81 ± 1.77 |

The last row requires positive scores for **both** alternatives under both
methods on all eight questions. When we instead retain each question with that
support, we keep 2,012 comparisons of 337 example spellings and 7,752 of 1,443
quotation spellings. Averaging the remaining comparisons within each spelling
gives differences of +2.76 ± 3.33 and −0.21 ± 1.96 points.

These are different spellings in each frequency band. The high-count groups
still give no clear advantage, even though witness ties fall to 5.83% and 1.34%.
The corpus can contain thousands of pages with a spelling and few examples of
one particular use. The experiment does not tell us how many times each reading
occurred in training. It also does not test whether broad topics are easier to
separate than closely related senses of one entry. See [the plan](plan.md) and
[all counts, including development](results.txt).

## What entered the comparison

1. Use the
   [English Wiktionary archive and index](../../corpus/entries/README.md) as an
   external source of questions. Exclude the earlier 24 spellings. Require a
   single highlighted span equal to the entire alphabetic head including case.
   Verify the token boundaries with the Structured tokenizer. Require exactly
   one occurrence after case folding in the entire text. Take two examples from
   each of two senses of **one entry**, with different nonempty gloss lists.
   Take the first feasible entry, senses and passages in archive order per
   folded spelling and kind, without inspecting training support. A quotation
   needs a reference. Require four different visible windows and distinct
   nonempty reference strings after folding case and collapsing whitespace.
   Usage examples can have no source information.
2. Start with 780 example spellings and 5,005 quotation spellings. Give the 251
   overlapping spellings to the example panel only. Six visible token sequences
   repeated across selected quadruples. Remove all 12 affected quotation
   quadruples. Check every remaining visible window against the entire training
   index. Remove the whole quadruple if any eight consecutive case-folded tokens
   occur verbatim, or the entire window for shorter passages. This removes 268
   example and 150 quotation spellings without replacement. Shorter echoes or
   changed quotations can remain. Distinct references can still mean the same
   book. A stricter check drops every spelling sharing a reference with another
   initial quadruple. On 3,442 remaining quotation test spellings the scores are
   50.83% for witness and 55.00% for global counts.
3. Hold out for development each spelling whose SHA-256 interpreted as a
   big-endian integer is divisible by ten. This gives 57 example and 453
   quotation spellings. The other spellings form the test above. We knew
   [earlier availability counts](../../corpus/entries/README.md#which-spellings-have-multiple-example-uses).
   Comparison rules were fixed before scoring. The archive is machine extracted,
   so examples can be mislabeled and different gloss lists need not identify
   distinct concepts.
4. Use the [same direct comparisons](../uses/README.md#a-matrix-inside-a-cell).
   Training sees only the Structured Wikipedia training abstracts. The
   evaluation words tell us which cells of that fixed matrix to read. Neither
   definitions, sense assignments, reference strings nor excerpt groupings enter
   the observations. The focus is the first occurrence per training abstract.
   Cues are distinct alphabetic words other than the focus within 16 tokens on
   each side with training counts from 1 to 500,000.
5. For each use A compare its partner B against each of the other two uses C.
   Remove every folded cue shared by any two of A, B and C from all three.
   Compare A with each alternative by averaging over all remaining cue pairs.
   For cues $x,y$ the witness score counts training origins of the focus with
   both cues, divided by the geometric mean of the numbers with each cue. The
   global score counts token pairs up to 32 positions apart anywhere within a
   training abstract, divided by the geometric mean of the two token
   frequencies. Missing evidence scores zero. Prefer the higher score.

## Reproduction

Prepare the [Structured training index](../uses/README.md#reproduction) and
[entry index](../../corpus/entries/README.md#reproduce). Run from the repository
root. The training scanner holds the indexed text and one spelling's columns at
a time. The shuffle uses C++ standard library shuffling with a fixed seed, here
GCC 16.2.1. This differs from the earlier Python random permutation. The
unshuffled counts, offsets and intersections agreed with the earlier Python
implementation on ten dev spellings covering one to five digits of support in
each panel.

```sh
d=tmp/symbols/allpairs/use_replication
mkdir -p "$d"
g++ -std=c++20 -O3 ai/training/allpairs/uses/scan.cpp -o "$d/scan"
g++ -std=c++20 -O3 ai/training/allpairs/use_replication/witness.cpp -o "$d/witness"
python3 -m unittest ai.training.allpairs.use_replication.test_replication
python3 -m ai.training.allpairs.use_replication.panel
python3 -m ai.training.allpairs.use_replication.queries
"$d/witness" tmp/symbols/structured/index/text "$d/mask" < "$d/queries" > "$d/cells"
python3 -m ai.training.allpairs.use_replication.score dev
python3 -m ai.training.allpairs.use_replication.score test
```
