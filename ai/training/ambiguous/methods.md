# How the constructions and checks work

The [main experiment](README.md) extends the
[two-sentence construction](../beyond/) to the problem of multiple Meanings in
[Similarity from Symbols](../../symbols.md). Equal Masses align rows, different
origins supply different sets of observed positions, and longer Collections can
move into a new sentence by aligning their boundaries. We use additional
evidence from the positions of two specified Masses. The paragraph window,
counts, length bounds and ordering of tests below are experimental choices. The
paper leaves them open.

## Using the noun and its cue

Let $x$ be the given ambiguous word and $z$ the cue. Retain the case-folded
opening for position and repetition checks. Samples, counts and candidates come
exclusively from the [PG-19 training index](../completion/). A “row” here means
a training paragraph.

For an origin $u$ use a stride through its indexed positions starting at the
first, taking the smallest positive integer stride giving at most 120,000 hits.
The [index](../completion/index.py) groups positions by the two previous Masses.
Retain only the first sampled occurrence on each row. Count a word $v$ once per
retained row if it appears in positions +1 through +40 from $u$ in the same row.
Call that count $n(u,v)$, and let $f$ count all occurrences. Give a word $v$ the
following value when it differs from $u$ and occurs 2,000 to 1,500,000 times in
training. Otherwise assign zero.

$$
R(u,v)=\frac{\max(0,n(u,v)-1)}{f(u)+f(v)}.
$$

This asks for repeated evidence and gives less preference to a connection easily
obtained by two common words. A row contributes at most once, while the
denominator counts occurrences. The result is a comparison for choosing between
candidates. It is neither a probability nor a measure of how often a word can
occur grammatically.

At a sampled $x$, also record whether $z$ occurs within 40 places in either
direction in the same row. Let $N$ be the number of such rows and $J(v)$ the
number of those rows with $v$ in +1 through +40 from $x$.

| Comparison | Value for a word $v$                                                                                   |
| ---------- | ------------------------------------------------------------------------------------------------------ |
| Noun       | $R(x,v)$                                                                                               |
| Cue        | $R(z,v)$                                                                                               |
| Shared     | $\min(R(x,v),R(z,v))$                                                                                  |
| Together   | If $J(v)>1$ and $v$ passes the same frequency bounds, use $1+(J(v)-1)/(N+f(v))$. Otherwise use Shared. |

The extra one puts any recurring joint evidence before the fallback. A second
appearance of $x$ can itself provide evidence under Together. Cue can also favor
$x$ in A, whereas Shared has zero there. At `bill` with `passed` we found 4,227
joint rows. `house` occurred after `bill` on 745 of these, `majority` on 196 and
`proceedings` on 18. This is why pieces containing those words can compete even
when their own source paragraph lacks one of the marked words.

Even Noun can give different continuations for a pair. The changed word remains
excluded from candidate text and occupies a position in the opening when
checking fit.

Displaced substitutes another cue for $z$ **only** in Shared's comparison.
Within each author's list rotate all cue pairs by the first positive offset for
which neither new cue occurs in either receiving opening. Reverse each incoming
pair by a fixed hash of the first receiving case identifier. This preserves the
exact supply of cue words. A displaced cue can still be related by accident.
Continue to exclude the true cue from the text.

## Constructing the additions

1. Use the [shared writer](../beyond/run.py) to find a comma followed by `and`
   in positions +1 through +40 from the source origin. The second Mass is the
   most frequent alphabetic one immediately following a comma in a stride sample
   of at most 100,000 commas. All four source origins are $x$ except for C and D
   in Shift and Switch, which use $z$.
2. Take A or C immediately before the comma, starting a paragraph or following a
   period. Take B or D immediately after `and`, ending just before a period.
   Each piece has four to eight different alphabetic words, each used at least
   2,000 times in training. At least one in twenty sampled occurrences of its
   final word followed by a period must end the paragraph (cap 256). Check for
   an occurrence of the same piece between two periods in a book other than its
   source book. Keep up to four distinct such books. Flexible and Anchored omit
   this check for A, recording zero for its book count.
3. Exclude both marks, allowing $x$ only in A where it is mandatory. Exclude
   other distinctive words of the opening in both additions. A word is
   distinctive if it is known, alphabetic and occurs at most 1,500,000 times in
   training, excluding the connector. A and B may share no distinctive word.
   Apply the same rule to C and D and also exclude all distinctive words of the
   first addition from the second. Use four different source books. Books
   supplying a separate use need only differ from the source book of that piece.
4. A piece takes the largest comparison value of its words. For each side prefer
   that value, then number of source positions and positional fit to the prior
   text. Fit gives one for an equal first word and one for any additional equal
   word at matching interior positions. The prior is the opening for A and B,
   then B alone for C and D. Ties favor the descending tuple of word IDs in the
   index. Try the first position for that piece outside previously used books
   and keep up to 60 eligible pieces per side.
5. Align the comma Collections and consider pairs of pieces. Prefer the smaller
   of the pieces' two values, then the larger, fit to one another, smaller of
   the two separate-book counts, then the left piece's fit to the prior text.
   Break ties by earlier left then right source position. Choose the first pair
   passing the reuse tests. A new sentence may reuse at most three quarters of
   its tokens consecutively anywhere in training, checking both with the comma
   and without it, omitting the final period. Freeze it before attempting the
   next. There is no second choice of the first sentence if the last fails.

Together combines evidence from both marks to choose pieces anywhere in the
sampled positions after $x$. Anchored additionally requires the $x$ actually
moved into A to be within 40 places of $z$ on its own row. Shift keeps Shared's
first addition and uses Cue for its second. Switch keeps Together's first
addition and keeps Together for its second, changing only the sites supplying C
and D.

The [replication](replication.md) holds the rule for C and D constant. It
compares the single-use permission for A under all four word comparisons.

## Checks on interpretation

Readers used the [same instructions](reading.md) for new and old nouns. Within
each task a text, target and pair of glosses produce a single display even if
many rules or openings yield it. Sort the two glosses and reverse by a hash of
the displayed text, target and glosses. The answer depends on the opening, so
the identical display can be right for one opening and wrong for the other. The
full-passage task includes neither target nor gloss labels. A fixed hash
determines the order of displays and which batch receives which version. Each
reader gets at most one version per target. Each batch is read twice by agents
with no preceding conversation.

The original readers agreed on the exact code for 96/96 openings, 286/291 first
additions, 412/422 second additions and 414/473 passages. For new text on the
same nouns these figures were 155/155, 93/96 and 200/232. Identical displays
retained their original ratings. For the later skeptical reading, mix every
whole-passage pass with an equal number of other distinct passages chosen by
hash. Readers agreed on 38/38 decisions. These agreements can include shared
mistakes. The first-sentence continuity judgment is part of the full passage
task. It can change if the following sentence changes. The isolated reading of
an unchanged first sentence cannot.

Each table entry below counts nouns with **both** interpretations correct among
the original 48. Screen S1 and S2 separately. Within a stage, exclude the pair
if either output contains a word with the same first four letters as either cue
(the whole word for a shorter form). Also check against the noun in S2. This
crude screen misses some related spellings and excludes some unrelated ones.
Neither cue actually appeared in S2. The alternate cue appeared in S1 six times
for Noun, once for Displaced, twice each for Together, Flexible and Switch, once
for Anchored and zero times otherwise.

| Rule      | S1 after screen | S2 after screen |
| --------- | --------------: | --------------: |
| Noun      |               0 |               0 |
| Cue       |               3 |               5 |
| Shared    |               2 |               3 |
| Together  |               2 |               7 |
| Displaced |               1 |               0 |
| Shift     |               2 |              12 |
| Flexible  |              15 |               8 |
| Anchored  |               6 |               7 |
| Switch    |               2 |              10 |

## Attrition and overlap

No opening's full word sequence occurred in any training row. Across the 96
openings the number of sampled rows with the two marked words nearby ranged from
four to 7,730, median 241. Every noun had at least 2,000 uses. One cue had
fewer.

For `bass`, `bat`, `cell`, `mole`, `quarry`, `trunk` and `yarn`, the A search
found no qualifying separate use. Each had at least 60 eligible pieces without
that check. That accounts for the 14 missing first additions in each main rule.
Shift and Switch also failed on S2 after `crane` with `pulley`. Anchored lost 30
first additions, 19 with no A containing the noun near the cue and 11 with such
an A but none passing the remaining filters.

A separate [audit](../beyond/audit.py) searched every observed connector
position for the longest matching words around it without punctuation,
respecting paragraph boundaries. This catches copies that changed more than the
comma. It also searched for the two entire pieces in order anywhere in one row.
One reused word or piece can still look very specific.

| Output set       | Distinct sentence bodies | Both pieces in order in one row | More than 75% in one run | Entire | Mean longest run as a fraction of body |
| ---------------- | -----------------------: | ------------------------------: | -----------------------: | -----: | -------------------------------------: |
| Main six rules   |                      712 |                               6 |                        4 |      0 |                                 61.12% |
| Three follow-ups |                      419 |                               3 |                        0 |      0 |                                 61.61% |

These rows count distinct bodies within each set of _completed_ passages. The
sets overlap. The extra first sentence from the failed Shift and Switch appears
in a completed main passage. Recounting the four pieces per completion from the
recorded text and sites found the additional period-bounded use for all 328
pieces in each main rule with 82 completions and all 324 in Shift and Switch. It
found 289 of 384 in Flexible and 199 of 264 in Anchored. For each, exactly one A
still had such a use elsewhere. Permission to use a single position thus changed
the kind of material moved.

## Reproduce

Run from the repository root with Python 3.12 or later. The small tests need no
downloaded books. Generation and source checks use the [corpus](../corpus/) and
[PG-19 training index](../completion/) under `tmp/symbols/pg19`.

```sh
python3 -m unittest ai.training.ambiguous.test_ambiguous
python3 -m ai.training.ambiguous.run example --noun bill --cue passed \
    --prompt 'After much delay the bill was finally passed on Monday.'
python3 -m ai.training.ambiguous.positions example --noun bill --cue passed \
    --prompt 'After much delay the bill was finally passed on Monday.'
```

The first example command omits Displaced because an individual opening has no
panel to rotate. The second includes Switch. The line below each output gives
the two comma positions then two separate uses, separated from the corresponding
numbers for S2 by a slash. These are offsets into the index text array. A
missing separate-use requirement is marked `-1`. Use the following commands to
rebuild all the questions, verify their IDs against the archived judgments and
rerun the tables.

```sh
python3 -m ai.training.ambiguous.openings --blind
python3 -m ai.training.ambiguous.openings
for panel in af gp qz
do
    python3 -m ai.training.ambiguous.run "$panel"
    python3 -m ai.training.ambiguous.positions "$panel"
done
python3 -m ai.training.ambiguous.score --blind
python3 -m ai.training.ambiguous.score
python3 -m ai.training.ambiguous.score --positions --blind
python3 -m ai.training.ambiguous.score --positions
python3 -m ai.training.ambiguous.review --blind
python3 -m ai.training.ambiguous.review
python3 -m ai.training.ambiguous.audit
python3 -m ai.training.ambiguous.audit --positions
python3 -m ai.training.ambiguous.audit --example
```

The last command gives the four source uses for the `bill` example. The
[replication](replication.md) has its own commands. All scratch files are in
`tmp/symbols/beyond/ambiguous`. Rows of `*.tsv.out` contain case identifier,
rule, opening, noun, comparison cue, first addition, second addition, sites and
longest exact runs in the two bodies and their concatenation with the
intermediate period. Failed constructions have blank fields.

The `--blind` commands write sorted, unlabeled reading batches. Other scoring
commands verify that every display has exactly one pair of ratings. The archived
[opening](validate.tsv), [first](first.tsv), [second](second.tsv) and
[passage](passages.tsv) ratings for the original comparisons are complemented by
the additional [first](extra-first.tsv), [second](extra-second.tsv),
[passage](extra-passages.tsv) and [strict](strict.tsv) ratings. Re-running a
reading with new agents may of course change their judgments.
