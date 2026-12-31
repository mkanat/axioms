# What happens when each choice becomes the next origin?

Earlier paragraphs help recover short continuations and change how a
construction gets stuck. In PG-19 the rule using three origins and the document
recovered **1,535 of 68,520** three-position continuations. It recovered only
**222 of 58,788** through six positions. All 222 occurred somewhere in training
or in the earlier book text when the hidden positions were restored **after
scoring**.

This test applies the [one-position comparison](../README.md) repeatedly. It
uses the changing origin and alignment of Collections in
[Similarity from Symbols](../../../../symbols.md). The choice rules, ties, end
marker and tests are experimental extensions.

## Try a continuation

After [preparing the indexes](../README.md#reproduce), compile the small lookup
program below. A prompt or history file should use the corpus tokens, including
spaces around punctuation. A history file has one paragraph per line. Add
`--history path/to/history.txt` to supply one.

```sh
mkdir -p tmp/symbols/passages/scale
g++ -std=c++20 -O3 ai/training/passages/scale/steps/next.cpp -o tmp/symbols/passages/scale/next
python3 -m ai.training.passages.scale.steps.write pg19 'on the other' --origins 3 --limit 12
python3 -m ai.training.passages.scale.steps.write pg19 --row 43821
python3 -m ai.training.passages.scale.steps.write wiki --row 1153
```

The last two commands recover the visible history, print the continuation with
and without that history, and identify witnesses for each choice. The default
uses up to two origins. The following examples were selected after scoring.

**PG-19 row 43821.** After `london , published by`, the training choice gives
`the way , and the other`. Using the earlier book gives the exact
`j . taylor high holborn .`. No earlier visible paragraph contains all six. Rows
43756 and 43806 supply `taylor high holborn`, with the final period hidden. Rows
43040 and 43715 supply `high holborn .`. Restoring the masks afterward reveals
seven earlier copies of this imprint.

**WikiText row 1153.** After `san francisco ,`, both rules select `california`
from training. The two-origin construction then differs.

| Evidence             | Continuation                      |
| -------------------- | --------------------------------- |
| Training             | `california , and the other hand` |
| Also use the article | `california . a replica of san`   |

The second is the actual continuation. Row 1150 supplies the period and contains
all six positions. It does not contain the entire continuation together with the
last two origins of the prompt.

## Construction and scoring

1. Use every fixed open cut in the [scale study](../README.md). Keep up to six
   positions permanently hidden in **each** earlier paragraph, starting at its
   cut. Include a paragraph end among the six if it falls in range. These larger
   holes make the history different from the single-position test.
2. Ask which Mass occupied +1 relative to the last visible origin and +2
   relative to the previous one in the same paragraph. Use every such training
   observation. If there are none, keep only the +1 requirement. A missing last
   origin cannot be skipped.
3. **Document** compares equally shaped observations in training and the visible
   earlier document, choosing the longest occupied alignment and preferring
   local counts on equal length. **Shuffled** uses each earlier paragraph with
   alphabetic Masses permuted among its visible alphabetic positions. The
   original holes, punctuation and counts remain.
4. Choose the most frequent Mass under that alignment. Resolve a tie by earliest
   witness in the chosen source. Append the result to the current construction
   and move the origin. A guess never enters a later paragraph's evidence. Stop
   on an explicit end, an empty choice or the length limit.
5. Score a hit through position _h_ only if every position through _h_ matches
   the writer. Include all prompts with _h_ reference positions available,
   counting end as a position. The generator cannot see reference length. This
   measures one particular continuation. Other plausible writing earns zero.

The [first test](plan.md) used two origins and six choices. After finding cycles
we ran a [follow-up](width.md) on the same prompts. It first requires the target
at +1, +2 and +3 relative to the last, second-to-last and third-to-last Masses
together. It then tries the original two positions and finally one. Both widths
ran through twelve choices for the cycle check. We verified that the first six
outputs and ties for two origins were unchanged. The follow-up is exploratory.

## Exact continuations on held-out documents

The heading 2 or 3 denotes the maximum number of origins. Entries are integer
hits with earliest-witness ties. Each source uses only its own training data.

| Source   | Positions | Eligible | Train 2 | Document 2 | Shuffled 2 | Train 3 | Document 3 | Shuffled 3 |
| -------- | --------: | -------: | ------: | ---------: | ---------: | ------: | ---------: | ---------: |
| WikiText |         1 |    1,952 |     439 |        468 |        398 |     483 |        511 |        463 |
| WikiText |         2 |    1,911 |      89 |        111 |         75 |     136 |        155 |        133 |
| WikiText |         3 |    1,870 |      15 |         34 |         13 |      53 |         72 |         53 |
| WikiText |         6 |    1,773 |       1 |          7 |          1 |       6 |          8 |          5 |
| PG-19    |         1 |   75,082 |  17,848 |     18,583 |     14,490 |  19,485 |     20,072 |     18,388 |
| PG-19    |         2 |   71,776 |   3,256 |      4,343 |      2,412 |   4,604 |      5,352 |      4,228 |
| PG-19    |         3 |   68,520 |     456 |      1,083 |        322 |   1,054 |      1,535 |        922 |
| PG-19    |         6 |   58,788 |      75 |        140 |         77 |     105 |        222 |        103 |

On the three-position test with three origins, Document improved 46 books, tied
six and lost on seven. The mean gain giving each book equal weight was 0.78
percentage points. At six positions, 26 improved, 31 tied and two lost. WikiText
had only two improved articles, 56 ties and one loss at six.

[Full scores](results.tsv) also give the expected exact credit with a uniform
choice at each tie. At each move only the branch still exactly matching the
reference can survive. Divide its credit by the tie size if the next reference
Mass is among the winners, otherwise give zero. This is a scoring calculation.
The concrete generation uses only its own choices. For PG-19 at six positions,
training and Document score 75.00 and 136.76 with two origins, 106.20 and 224.98
with three.

## When does an extra origin help?

After generating the paths, we asked what the earlier document had allowed at
the last two positions. With two origins, Document must choose a previous filler
whenever there is one. That makes a change of filler impossible. Three origins
can let a stronger training observation win.

The [first-choice breakdown](conflicts.tsv) for PG-19 separates the effects.
These counts use the six-position masks, so they differ from the single-position
study.

| Earlier visible uses of the last two origins | Prompts | Document 2 hits | Document 3 hits | Change |
| -------------------------------------------- | ------: | --------------: | --------------: | -----: |
| Only other continuations                     |  22,407 |               0 |           1,745 | +1,745 |
| The actual continuation among them           |  19,076 |          10,291 |           9,609 |   −682 |
| No complete match, including missing origins |  33,599 |           8,292 |           8,718 |   +426 |

All 1,745 gains in the first row have a training witness for the longer
alignment and no local witness at that length. In 7,254 prompts even the longer
alignment had previously led only to other continuations. Both rules missed
every one. The opposite also occurs. Among 2,504 prompts where the right
continuation had followed the last two origins but a different one had followed
all three, the shorter rule got 550 right. The longer rule had to miss all
2,504. Finer positional distinctions can exclude a valid next Mass.

## How many recoveries require a new sequence?

For each width, consider six-position hits added by Document and corresponding
training hits lost. The last three columns count added hits only. “With origins”
requires all available preceding origins too. “Neither” means the target six
were absent as a contiguous sequence in both training and the visible history.

| Source   | Origins | Added | Lost | Earlier visible | With origins | Neither |
| -------- | ------: | ----: | ---: | --------------: | -----------: | ------: |
| WikiText |       2 |     6 |    0 |               6 |            5 |       0 |
| WikiText |       3 |     3 |    1 |               3 |            3 |       0 |
| PG-19    |       2 |    66 |    1 |              61 |           53 |       3 |
| PG-19    |       3 |   125 |    8 |             116 |          100 |       5 |

The [witness ledger](sources.tsv) records paragraph IDs for inspection. For
PG-19 with two origins the three exceptions comprise the publisher's imprint
above, recovered twice, and a back-of-book index entry in row 27225. The five
exceptions at three origins all occur in earlier paragraphs if the masks are
restored after scoring. The evidence supports assembling fragments of repeated
constructions. These trials say little about producing new Meaning.

## Do alphabetic continuations behave the same way?

In PG-19, 61 of the 75 training-only six-position hits with two origins consist
of six repetitions of a dash token or a period. Another check requires at least
eight tokens on each side of a cut, requires the last two origins and all scored
targets to be alphabetic, and removes cuts whose centered sixteen tokens occur
in training. This is a post-scoring sensitivity check prompted by formatting in
the development books. Shorter and edited overlaps can remain. The word-only
restriction applies to the last two origins for both widths so their prompts are
identical.

| PG-19 positions | Eligible | Train 2 | Document 2 | Train 3 | Document 3 |
| --------------- | -------: | ------: | ---------: | ------: | ---------: |
| 1               |   19,754 |   3,837 |      3,764 |   4,399 |      4,372 |
| 2               |   16,439 |     530 |        563 |     796 |        842 |
| 3               |   13,621 |      34 |         70 |     101 |        166 |
| 6               |    7,874 |       0 |          0 |       1 |          6 |

Local evidence now costs first-position hits, while still recovering more short
sequences. Six exact hits among 7,874 opportunities remain too few to establish
broad construction ability.

## Why can a construction repeat forever?

With fixed evidence and a deterministic tie choice, the last two or three Masses
determine the next choice. Revisiting that whole state forces the same future.
We count the initial state and each state reached after adding a Mass. A
repeated pair under three origins can have a different predecessor.

On PG-19, two origins turn `on the other` into `, and the other` over and over.
Three origins allow `hand` after `on the other`, but still produce the cycle
after `and the other`. Of 48,945 two-origin training cycles by move twelve,
48,382 rotate the same four Masses. No repetition filter was used.

| Source   | Origins | Evidence | Cycles by 6 | Cycles by 12 | Paragraph ends by 12 |
| -------- | ------: | -------- | ----------: | -----------: | -------------------: |
| WikiText |       2 | Training |           0 |            0 |                1,361 |
| WikiText |       2 | Document |          11 |          114 |                  423 |
| WikiText |       3 | Training |           1 |            3 |                  648 |
| WikiText |       3 | Document |           2 |           11 |                  488 |
| PG-19    |       2 | Training |      15,936 |       48,945 |               15,040 |
| PG-19    |       2 | Document |       2,500 |        9,831 |               30,914 |
| PG-19    |       3 | Training |       3,416 |       32,531 |               22,147 |
| PG-19    |       3 | Document |         467 |        2,211 |               22,788 |

For three origins on PG-19, Document reduced repeated pairs from 38,976 to 7,783
by move twelve. Ends increased by only 641. The large drop in cycles cannot all
be attributed to earlier termination. WikiText behaves differently. Adding the
document **increased** cycles and reduced ends at both widths.
[State counts](states.tsv) include shuffled controls and abstentions.

## Reproduce

Run the [scale tests](../README.md#reproduce) first and compile `next` as shown
above on a system with C++20 and POSIX memory mapping. Then run

```sh
python3 -m unittest ai.training.passages.scale.steps.test_steps ai.training.passages.scale.test_analysis
for corpus in wiki pg19
do
    for split in dev test
    do
        for stage in run report repeats interior width width_report sources conflicts
        do
            python3 -m "ai.training.passages.scale.steps.$stage" "$corpus" "$split"
        done
    done
done
python3 -m ai.training.passages.scale.archive --check
```

[run.py](run.py) and [next.cpp](next.cpp) generate concrete paths and
[report.py](report.py) checks every first-position training tie against the
independent scan. [width.py](width.py) and [width_report.py](width_report.py)
check both widths. [repeats.py](repeats.py), [sources.py](sources.py) and
[interior.py](interior.py) inspect overlap only after generation.
[conflicts.py](conflicts.py) checks which local choices were forced. The
per-prompt traces stay under `tmp/symbols/passages/scale`.
