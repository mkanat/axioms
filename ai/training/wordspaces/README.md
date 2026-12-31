# Finding words before we know any words

Give the program `thehorsejumpedoverthe`. It has seen seven books with all their
spaces removed. Its first division is `the horse jump ed over th e`. After
aligning its proposed word edges across the books it gives
`the horse jumped over the`. Asked for the next word, it says `side`. The same
procedure gives `the catran` for `thecatran`.

No Books training row contained `jumpedoverthe`. The inferred pair `over the`
did, with 287 following units. The most common follower was `side` with 23
witnesses. One of them was `jump over the side`. A mistaken division also became
evidence. Among the 179 different followers was `ir`, nine times. Every one came
from splitting `their` into `the ir`.

On 2,074 held-out Wiki paragraphs, **79.82% of the words came back with both
ends right and no extra cut inside**. Repeated alignment accounted for much of
that success. The program could even recover 449 of 1,070 occurrences of
spellings absent anywhere in the unspaced training text. Errors accumulate
quickly. Of the 1,760 paragraphs with at least 20 words, just one came back
entirely right.

For [case-preserving divisions of Tatoeba and Structured Wikipedia](stream.md),
we applied the same rule to over nine million rows and checked how the choice of
recount rows affected the result.

## Try it

From the repository root, with Python 3.12 or newer and `g++` supporting C++20,
[prepare Books and Wiki](../corpus/README.md). The unit tests use only small
invented rows and the demo needs just Books. The complete runs keep their
intermediate files in `tmp/symbols/wordspaces/work/`. Add `--corpus books` to
either `run` command for a short experiment. The audit reads the saved results
for both corpora. A full development run took 2 minutes 36 seconds on one core
and peaked at about 1.2 GiB of RAM on our machine. Repeating the test with
Python 3.12 after the initial Python 3.14 run reproduced all 42 saved files and
all printed scores byte for byte.

```sh
python3 -m unittest ai.training.wordspaces.test_wordspaces
python3 -m ai.training.wordspaces.demo thehorsejumpedoverthe thecatran
python3 -m ai.training.wordspaces.run dev
python3 -m ai.training.wordspaces.run test
python3 -m ai.training.wordspaces.audit test
```

[run.py](run.py) supplies only lowercase ASCII letters and row breaks to the
[aligner](align.cpp). It strips every other character, even inside a token. For
scoring, each original token that keeps any letters counts as one word. For
instance, `A-B` counts as `ab`. Tokens consisting entirely of digits or
punctuation disappear. This tests recovery of the supplied tokenization under a
lossy projection. Even `apart` could be written `a part`.

The two corpora use separate training observations. We chose rules and cutoffs
by inspecting development scores and examples with their answers, then fixed
them before the test runs. **The training observations for segmentation never
include spaces.** There is one separate next-word comparison using supplied
boundaries.

## What can move around a run of letters?

[Similarity from Symbols](../../symbols.md) suggests aligning equal Masses,
comparing columns of signed positions, then changing the origin. We add a
hypothesis. When many different letters can occupy the position just beyond a
Collection, we may have reached the edge of a movable unit.

1. **Align on the left.** For each possible gap, take runs of one through ten
   letters ending there. Find every training occurrence of each run, including
   overlaps. Put the origin at its last letter. How many different symbols
   occupy position +1 in at least 1% of those occurrences? The row end is one
   possible symbol.
2. **Align on the right.** Start runs at the same gap. Put the origin at the
   first letter of each run and inspect position −1, including row start.
   Average the column counts separately on each side, giving a run of length $k$
   weight $k^2$ so that a longer match has more say. A side with no qualifying
   run gives zero.
3. **Propose a cut.** Average the two sides. Keep a score at or above the cutoff
   if it exceeds the score to its left and equals or exceeds the one to its
   right. Ignore comparisons outside the row. Row edges are always given. A
   local peak cannot select two adjacent gaps, so this first rule cannot enclose
   an internal one-letter word.
4. **Change the origin again.** Apply the same rule to a set of training rows.
   For each run, replace its +1 count by the fraction of occurrences ending at a
   proposed cut. Replace the −1 count by the fraction starting at one. Recompute
   the two averages with the same weights. Keep every gap scoring at least 0.45,
   allowing adjacent cuts. Repeat this recount and placement four times. Only
   training rows supply the new fractions.

| Training observations                     |        Wiki |     Books |
| ----------------------------------------- | ----------: | --------: |
| Letters in the first alignment            | 402,917,664 | 3,574,012 |
| Minimum occurrences of a run              |         100 |        10 |
| Runs meeting the minimum                  |   2,616,692 |   271,331 |
| First cut requires an average of at least |          12 |        11 |
| Rows used in each recount                 |      17,213 |    46,001 |
| Letters in those rows                     |   8,000,137 | 3,574,012 |

For the recounts take complete rows in file order through eight million letters
or the end of training. Keep the original run inventory and require at least
five observations in this portion when computing the fractions. This limits the
work per pass. A cut inferred in one pass is evidence in the next. There is no
guarantee that repeating this improves the answer.

### An example we can count by hand

Take every ordered pair from `abc`, `def`, `ghi`, `jkl`, `mno`, repeat each pair
ten times and erase the space within each row. Use two for the minimum count and
the cutoff in this small example. On `abcmnoghidefjkl` the first answer is
`abc mnoghidef jkl`. Why did it miss the gap after `mno`?

With `o`, `no` or `mno` as origin, the next column has six possibilities, the
five initial letters and End. With `cmno`, `bcmno` or `abcmno`, only End
remains. The weighted average is $(6 \times 14 + 1 \times 77) / 91$, less than
two. The other side gives the same answer. But inside every two-unit training
row the first rule found the central gap. Now all six origins on the left end at
a cut every time, and all six on the right start at one. The new score is one.
The very first recount gives `abc mno ghi def jkl`. The
[tests](test_wordspaces.py) check both answers.

### One last comparison using whole Masses

Count how often each retained run was a complete inferred unit in the fourth
recount. Divide by all its occurrences in those training rows. Use zero unless
there are at least three complete witnesses. A proposed division into two units
gets the lower of their two fractions.

First consider splitting each inferred unit. Then go left to right over
neighboring units, considering keeping, moving or removing the cut. Require a
strict improvement. Consider new cuts with fourth-pass scores of at least 0.2,
scanning from the left, and leave cuts above 0.7 in place. In the first pass a
tie preserves the undivided unit. In the second a tie preserves the old cut if
possible, then the first best cut, then the undivided unit.

Books test row 1 from Austen's _Persuasion_ shows what each step contributes.

```text
First      this was the page at which the favourite volume al ways open ed
Recount 4  this was the pageat which the favourite volume always opened
Revised    this was the page at which the favourite volume always opened
```

## Which evidence matters on held-out rows?

Pool exact hits, proposals and original targets across the split. F1 is twice
the hits divided by proposals plus targets. A gap is internal to a row. A word
is a complete interval, so splitting `theatre` into `the atre` introduces one
extra gap and loses the word. Scores below are percentages. Wiki has 189,748
gaps and 191,822 words. Books has 104,362 gaps and 109,656 words in 5,303 rows
from two other books.

| Evidence                            | Wiki gap F1 | Wiki word F1 | Books gap F1 | Books word F1 |
| ----------------------------------- | ----------: | -----------: | -----------: | ------------: |
| Counts for the two touching letters |       51.20 |        17.16 |        57.34 |         25.69 |
| Insertions between two triples      |       58.20 |        26.95 |        62.26 |         33.36 |
| Left runs only, next column         |       77.33 |        49.86 |        72.71 |         44.43 |
| Right runs only, previous column    |       61.30 |        27.13 |        58.49 |         26.04 |
| Pool the two directions at each run |       73.67 |        41.82 |        70.42 |         38.22 |
| Both directions kept separate       |       83.94 |        61.95 |        80.01 |         54.99 |
| Recount 1                           |       89.47 |        73.34 |        89.25 |         72.59 |
| Recount 2                           |       90.48 |        75.64 |        90.94 |         76.24 |
| Recount 3                           |       90.89 |        76.55 |        91.27 |         76.88 |
| Recount 4                           |       91.03 |        76.85 |        91.21 |         76.64 |
| Revise using whole units            |   **91.85** |    **79.23** |    **92.39** |     **80.01** |

The touching-letter rule takes the count of `xy` divided separately by the
counts of `x` and `y`. Subtract the average from one and accept peaks of at
least 0.8. For insertions, take the three letters on either side and count how
often those triples have 0 to 10 intervening letters in the recount rows. Count
the positive lengths with at least one witness and at least a tenth as many
witnesses as length zero. Accept peaks of at least two lengths. Pooling
directions combines both neighbor columns before the 1% test. It keeps the order
inside each run. The direction comparisons all use the same cutoff as the
two-sided first pass.

The final Wiki division recovered 153,106 words in 194,660 proposed intervals
(78.65% precision, 79.82% recall). Books recovered 89,539 in 114,158 (78.43%,
81.65%). Both Books documents and all 59 Wiki documents improved in word F1 over
the first two-sided alignment. Only 35 of 2,022 Books rows with at least 20
words were entirely correct. On development the corresponding final word F1
scores were 80.18% for Wiki and 78.77% for Books.

### What supplied the information?

- **Row breaks.** Join even the training rows into one string. Recount on its
  first eight million letters or the entire string if shorter. Final word F1 is
  79.17% on Wiki and 80.31% on Books. Test rows are still separate.
- **Amount of text.** Use the 8,000,137 Wiki letters for the first alignment
  too, retaining the same thresholds. Only 54,038 runs qualify. Word F1 is
  48.01% initially and 66.32% after revision. More examples of what can occupy a
  column matter even with the same rows for every recount.
- **Order.** Shuffle letters within every training row with a fixed seed.
  First-pass word F1 falls to 4.20% on Wiki and 5.83% on Books. After the
  recounts neither gives any internal cuts. Only single-word rows can score.
- **Repeated rows.** After the run we checked for new exact matches created by
  stripping characters. Dropping the 29 nonempty Wiki rows and 69 Books rows
  matching a full training row leaves the final word F1 unchanged to two
  decimals. Parts of rows can still repeat.

### A cost of insisting on whole witnesses

Count recovery per occurrence of an original word missing from the training
token inventory. Then require the spelling to be absent **anywhere** within
every unspaced training row, including across former token boundaries.

| Original missing from | Occurrences | First alignment | Recount 4 | Revised |
| --------------------- | ----------: | --------------: | --------: | ------: |
| Wiki tokens           |       1,526 |             257 |       596 |     566 |
| Wiki letter stream    |       1,070 |             196 |       456 |     449 |
| Books tokens          |       2,630 |             502 |     1,009 |     867 |
| Books letter stream   |       1,893 |             368 |       778 |     692 |

Every revision replaces one or two intervals by intervals with positive
whole-unit support. Thus **a spelling absent from the stream can only survive or
be lost** during revision. It cannot first appear as a correct interval in this
step. We checked every such occurrence. Seven were lost on Wiki and 86 on Books.
Giving each distinct absent spelling equal weight, mean final recall was 34.84%
for 508 Wiki spellings and 30.17% for 587 Books spellings.

## Can the inferred Masses predict a whole next word?

Pick one word per row with at least two predecessors, using the hash of the row
number to select among eligible positions. Give the system only the unspaced
prefix ending immediately before this word. **The end of the prompt is a known
word edge.** Divide this prefix on its own. None of the letters of the target or
later context enter that division.

Use the revised divisions of the recount rows. Align on the last inferred unit
of the prompt, or on its last two as a Collection. Offer the most frequent unit
at +1. If two have no witness, try one. If one has none, use the most common
unit overall. Controls take the unit at −1 instead, or align the last four
letters of the prefix at an inferred cut and read the following unit. Both use
the same common-unit fallback. Share one point among all tied answers and credit
only the original whole word.

| Evidence                                                     | Wiki, 1,975 prefixes | Books, 5,105 prefixes |
| ------------------------------------------------------------ | -------------------: | --------------------: |
| Most common inferred unit                                    |                7.29% |                 4.09% |
| Preceding unit                                               |                1.78% |                 1.25% |
| Last four letters                                            |               10.90% |                 9.91% |
| Last inferred unit                                           |               12.77% |                10.51% |
| Last two inferred units                                      |           **14.00%** |            **11.07%** |
| Separate reference using supplied training and prefix spaces |               15.84% |                12.70% |

The reference uses the same last-two rule on the same rows. Giving it the
original divisions changes both the origins and the candidate words. The
inferred units carry useful information about direction and continuation. They
still leave most of the writer's choices unresolved.
