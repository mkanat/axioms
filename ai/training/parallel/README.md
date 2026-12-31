# A prompt can supply its own rows

```text
Box A holds wool.
Label A reads wool.
Box B holds silk.
Label B reads
```

Align on `reads` and the old continuation is `wool.` Aligning the two labels
also shows a change from `A` to `B`. Find another pair of rows exhibiting that
change. The boxes show a second change, from `wool` to `silk`. Carry it back to
the label. The program completes the prompt with **`silk.`**

This uses Mass, signed positions and the alignment of Collections from
[Similarity from Symbols](../../symbols.md). Extending an alignment into a new
row is our hypothesis. Nothing in the observations guarantees that a label
reports the contents. The same inference could put the wrong label on a box.

The first 60 designed prompts gave 18 exact completions by copying after
alignment, 28 by reusing changes from the prefix, and 30 by transferring
additional changes from other rows. Both extra endings already occurred in the
prompt. On Brown and Books, switching from corpus evidence to a simple copy rule
gave the best next-token result among the switches we tried.

[Can the program combine facts from separate records?](composition.md) We tested
112 further prompts requiring an unseen sequence of words. On the 72 requiring
material from multiple earlier records, the original transfer rule earned 16.5
exact completions and a new alignment rule earned 25.5. Exceptions often broke
both. On
[48 more structured prompts](composition.md#a-new-name-and-old-facts-in-the-same-answer)
mixing a new name or phrase with old facts, the latter earned 47.5. Here the
prompt often demonstrated how to construct an alternative ending. Even getting
two new words in sequence proved much harder on ordinary prose. In a
[scan of 41,758 possible cuts](composition.md#moving-the-cut-reveals-one-clear-transfer-in-ordinary-text),
only one of 264 eligible endings requiring words from separate earlier rows was
recovered. Completing `an invitation for the` in Carroll required **three**
specific earlier records.

## Try it

Run from the repository root. A literal `|` marks a row break. This also lets us
treat several sentences as one row. These examples need only Python.

```bash
python3 -m ai.training.parallel.run --prompt 'Box A holds wool.|Label A reads wool.|Box B holds silk.|Label B reads'
python3 -m ai.training.parallel.run --prompt 'In went the spoon. Out came the spoon.|In went the cup and the fork. Out came the'
python3 -m ai.training.parallel.run --prompt 'One fox, two foxes.|One box, two boxes.|One brush, two'
python3 -m ai.training.parallel.test_align
python3 -m ai.training.parallel.probe
python3 -m ai.training.parallel.probe --mixed
```

After [preparing the corpora](../corpus/README.md), omit `--prompt` to run the
three panels. Add `--examples` to print individual answers. These commands also
reproduce the tests on naturally occurring text. Use `--split dev` for the
development runs.

```bash
python3 -m ai.training.parallel.run
for corpus in brown books wiki; do
    python3 -m ai.training.parallel.run --corpus "$corpus" --split test
    python3 -m ai.training.parallel.run --attest "$corpus"
done
```

The prompts preserve case. Each run of word characters and each punctuation mark
is a separate Mass. For a prompt without `|`, use as row boundaries the Masses
that end at least 100 Brown training rows and end a row at least once in three
occurrences. These happen to be period, question mark, exclamation mark and
semicolon. If none occur, try each repeated Mass as a separator. Count positions
from Start where the final prefix agrees with at least two earlier rows,
excluding their terminal separator. Require a unique positive maximum.

## What information transfers?

[The code](align.py) considers a cut in each prior row wherever its distance
from Start equals the visible prefix length or the preceding Mass matches the
last visible Mass. There must be at least one shared Mass before the cut. If no
such cut exists, a new initial name can still inherit a position from Start when
two or more rows extend past the prefix width and all such rows agree on the
next Mass.

- **mass** takes every ending after the last visible Mass wherever it occurs.
- **copy** takes the longest uninterrupted match to the end of the visible
  prefix. Each occurrence votes for the continuation through its row's End. We
  added this [control](controls.py) after reviewing the initial results.
- **bag** prefers a matching last Mass, then the most shared Masses including
  multiplicity, then the closest prefix length. It removes the internal order
  requirement while preserving the anchor.
- **order** prefers a matching last Mass, then the most exact agreements at
  signed positions before the cut, then the most matching Masses in order with
  gaps allowed, then the closest prefix length. It copies the remaining row.
- **reuse** aligns on the longest common subsequence of Masses. A pair of
  nonempty intervals between successive anchors supplies a substitution. Include
  intervals against the two boundaries too. Apply it wherever the old interval
  recurs in the ending, preferring longer matches and leaving conflicting
  assignments unchanged. For instance, `Dovo calls to Dovo.` and `Pazu calls to`
  yield `Pazu.`
- **pair** adds one round of substitutions from other pairs of rows, as in the
  box example. With fixed boundaries this depends only on identity and order.
  [Tests](test_align.py) check both possible output positions in a six-symbol
  example under all 720 renamings. No word-specific Meaning is required.

The longest subsequence calculation takes a matching final pair when possible,
otherwise preferring to drop the last old symbol on a tie. Each equally best
alignment votes for a complete ending. Credit is divided equally among distinct
endings tied for most votes. An empty ending predicts End, while absence of a
candidate earns zero. No test supplies a target length or candidate list.

## Independent prompts

Two other agents using the same model wrote [60 prompts](prompts.tsv) and
[40 further prompts](replication.tsv). Each file has tab-separated category,
prefix and expected continuation. The procedures above were fixed before reading
either panel. These are designed probes with one author-preferred continuation
each. A different ending can be reasonable, particularly in a narrative.

| Exact entire continuation | Trials |  mass | bag | order | reuse | pair |
| ------------------------- | -----: | ----: | --: | ----: | ----: | ---: |
| Records                   |     10 |  3.25 |   4 |     4 |     8 |    9 |
| Narrative                 |     10 |  3.50 |   5 |     5 |     5 |    5 |
| Names                     |     10 |  1.25 |   3 |     3 |     6 |    6 |
| Lists                     |     10 |  1.83 |   2 |     2 |     3 |    4 |
| Scrambled records         |     10 |  3.00 |   3 |     3 |     5 |    5 |
| Exceptions                |     10 |  1.00 |   1 |     1 |     1 |    1 |
| First panel               |     60 | 13.83 |  18 |    18 |    28 |   30 |
| Second panel              |     40 | 19.48 |  33 |    33 |    39 |   39 |

Changing the order of prior records preserved all five successes in the first
half of the scrambled group. Scrambling words inside prior records reduced the
other five from four successes to zero. In the second panel, 32 prompts ask for
ordinary retrieval. On the eight parallel constructions alone, **order** got one
and **reuse** got seven. Within the first and second panels respectively, 10 and
6 of the exact **pair** answers had never appeared as an ending of an earlier
prompt row. That is the `new` column.

The stricter `fresh` check retains only alphabetic tokens, folds case and
requires their sequence to be absent as a contiguous span from every prior row
and the visible prefix. Only two of those ten first-panel successes qualified,
**the same** `green tent.` prompt with two orders of demonstration rows (5 and
45). Both came from **reuse**. The two extra successes unique to **pair** were
`silk.` and `a cup.` (7 and 33), both verbatim prior endings. None of the six
second-panel successes qualified. These checks concern the visible prompt only.

Repetition can be misleading. After
`Every coat was blue except Sam's red coat. June wore blue. Ben wore blue. Sam wore`
the program repeats `blue.` It found the pattern and missed the exception.

## What is the right Collection?

After inspecting the first panel, we explored whole repeated intervals. The
spoon example above illustrates the problem. Aligning on both occurrences of
`the` can leave only `fork` to substitute for `spoon`. The correct answer is
`cup and the fork.`

**whole** tries every decomposition of a prior row as `A X B X D` where X and B
are nonempty. Let the new row start with `A Y B` followed by a possibly partial
copy of Y. Y must be nonempty. Predict the rest of Y and then D. Intersect the
answer sets of rows that admit a decomposition. Use the result if unique,
otherwise retain **pair**. This raised first-panel exact credit from 30 to 33,
all on lists. It left all 40 second-panel answers unchanged. The intersection
refinement came after both panels and changed neither panel's results.

Why use different rows? The observation `begin a a bridge a a end` admits both
`a b end` and `b a end` after `begin a b bridge`. The repeated interval could be
`a a`, or just the two occurrences of `a` nearest `bridge`. Duplicating the row
adds no information. Adding `begin c bridge c end` selects `a b end`.

The tests enumerate all X and Y of one to three symbols over `a b` and every
exposed length of the second Y. With one row, 574 of 672 cases have a unique
answer and 606 are correct including fallback, versus 196 with **pair** alone.
The distinct second row resolves all 672. This checks a known construction under
an explicit repetition assumption.

## Can the program write a Mass absent from the prompt?

The second panel's remaining miss was `brushes`. This suggested another
recursion. When at least two equal-width rows differ in one visible column,
align each varying output column with that input column. Treat each pair of
words as one row of letters with a separator. Apply the same repeated-interval
calculation from both ends. Require a unique spelling common to all examples and
at least two distinct input Masses. Copy invariant output columns. If evidence
is missing or ambiguous, fall back to **whole**.

For `fox → foxes` and `box → boxes`, the observed repeating intervals include
`fox` and `box`. Substituting `brush` gives `brushes` from both. The second
panel now scores 40/40, an exploratory result. A third agent wrote an
[independent spelling panel](spelling.tsv) with 20 pairs of prompts. Each pair
has the same demonstrations and changes only the query. **letters** recovered
17/20 regular forms, including `berries`, `thieves` and `hiking`, and **0/20**
counterexamples. Rotating the input words among the demonstration outputs gave
0/40. The unmodified word-level rules also gave 0/40.

A simpler explanation fits every single answer. In each demonstrated pair,
remove the longest shared initial string of letters. If all remaining
source/target endings agree across examples, apply that edit to the query when
its ending matches. This **edit** control gave exactly the same 36 unique
answers including all 19 errors and abstained on all four ties. In a further
check, when each demonstration repeats its last source letter before a shared
ending, apply that repetition too if the first rule fails. **edit+repeat**
recovered `skipped` and `hotter`, giving 19/20 regular and 0/20 exceptions. The
panel gives no advantage to recursive letter alignment over simple suffix
replacement.

Can training text catch errors like `tooths`, `gooder` and `fastly`? The
following exploratory filters retain some of the 36 unique proposals. Four other
prompts yielded tied alternatives. Each cell gives correct / incorrect retained.
The final two rows use case-folded Masses.

| Evidence required                | Brown | Books | WikiText |
| -------------------------------- | ----: | ----: | -------: |
| None                             | 17/19 | 17/19 |    17/19 |
| Exact Mass anywhere              |  14/0 |  15/0 |     17/6 |
| Case-folded Mass anywhere        |  14/0 |  15/0 |     17/9 |
| +1 relative to final prefix Mass |   2/0 |   3/0 |     12/0 |
| −1 relative to final prefix Mass |   0/0 |   1/0 |      3/0 |

The largest corpus attested more errors. For example, `payed` occurs in
WikiText, but we never saw it immediately after `I` there, even folding case.
The +1 check kept four times as many correct spellings as the reverse check in
WikiText. Both cost coverage. These checks can decline an answer. They do not
supply `teeth` or `better` when the extrapolation fails.

## Does it help on ordinary prose?

Each trial supplies the first five tokens of a row and up to eight **complete
original preceding rows** from the same held-out document. A previous target
therefore becomes visible later. Generated text is never fed into a subsequent
trial. Brown and Books use the supplied rows. WikiText uses the Brown terminal
Masses above and paragraph breaks. All three fold case and retain punctuation.
We tested the original rules through **pair** here, then added **copy**.

On both development sets, the local continuation beat the
[training-only method](../continuation/README.md) on the next token when the
last visible Mass and at least two more signed positions agreed in one row. With
exactly two agreements including the last, the corpus method did better. We
fixed the three-match threshold before testing. The corpus method takes its
`repeated` first choices, `origins` distance to End and `replay` continuation
for each first choice. Replay uses the first training witness on a tie.
**Corpus + pair** switches to local answers at the threshold. **Corpus + bag**
uses three shared Masses, including the final anchor, allowing the other two to
move. **Corpus + copy** switches when at least the final two visible Masses
occur together in order. Only the prompt determines whether to switch.

| Test, first token or End | Trials | Corpus | Local pair only | Corpus + bag | Corpus + pair | Corpus + copy |
| ------------------------ | -----: | -----: | --------------: | -----------: | ------------: | ------------: |
| Brown                    |  5,480 | 946.96 |          406.13 |       969.29 |        981.96 |        994.96 |
| Books                    |  5,080 | 960.55 |          489.97 |     1,003.99 |      1,012.22 |      1,013.34 |

The signed rule chose local evidence on just 211 Brown and 195 Books prompts.
There, next token credit rose from 65 to 151.67 out of 406. Restricting the next
token to alphabetic Masses raised it from 30.83 to 96.5 out of 309. Across all
10,560 prompts, next token recovery rose from 18.06% to 18.88%. The gain on
Brown came from 16 documents, with 21 tied and eight worse among those affected.
Both Books test works improved. Copying an aligned ending alone gave the same
next-token score on those prompts.

How much of this came from repetition of a contiguous phrase? Of those 406
prefixes, 262 already matched the last three or more tokens in a row. They
account for **80.67 of the 86.67 extra next-token credits**. The other 144
account for six. Switching on two consecutive tokens alone selected 508 Brown
and 494 Books trials and gained 48 and 52.78 credits, respectively. On
development the corresponding gains were 42.08 and 71.18. These checks were
added after seeing test results. They give little reason to prefer the more
elaborate alignment rule here.

| Matching signed positions, including the last | Trials | Local pair | Corpus |
| --------------------------------------------- | -----: | ---------: | -----: |
| 2                                             |  1,362 |        224 | 232.20 |
| 3                                             |    248 |      70.50 |  44.83 |
| 4                                             |     81 |         32 |  13.67 |
| 5                                             |     77 |      49.17 |   6.50 |

Partial matches account for 44 of the 86.67 additional correct next tokens. The
threshold is imperfect. At exactly two matches the local rule lost on Brown but
won on Books, reversing the Books development result.

Choosing **when to trust the prompt** mattered more than ranking the candidate
rows. On the 406 prompts selected by signed positions, even the unordered
ranking got 149.17 next tokens. Letting the unordered rule also select the
prompts added 1,520 trials. On those extra trials it lost 18.4 next-token
credits against corpus replay, but gained 17 exact three-token prefixes.

| Exact continuation      | Trials | Corpus | Corpus + bag | Corpus + pair |
| ----------------------- | -----: | -----: | -----------: | ------------: |
| First three, Brown      |  5,082 |   4.33 |        26.33 |         19.33 |
| First three, Books      |  4,481 |   9.00 |        36.17 |         27.17 |
| Full, Brown             |  5,480 | 155.58 |       158.25 |        153.58 |
| Full, Books             |  5,080 | 181.37 |       200.37 |        197.87 |
| Full with a word, Brown |  5,165 |      0 |            5 |             0 |
| Full with a word, Books |  4,634 |    1.5 |         10.5 |           9.5 |

The looser rule recovered more three-token continuations. This score includes
only trials with at least three remaining tokens. Many exact full answers
consist only of punctuation or End. A complete answer containing at least one
alphabetic token was much harder. Only 89 of 5,165 such Brown endings and 183 of
4,634 Books endings used exclusively Masses visible in the prompt. That bounds
any rule confined to rearranging them.

In WikiText the local **pair** method alone got 899.45 first tokens out of 9,422
(9.55%), rising to 215.33/618 (34.84%) on the strong subset. Just 105 of 9,250
endings with a word used only visible Masses. Exact credit on those 9,250 was
10.83. Only 0.5 credit came from an ending absent as a suffix of prior prompt
rows. It was a repeated number in a list, with a second competing continuation.
Across all three test corpora, **pair** earned zero exact endings that passed
the stricter `fresh` check. The [follow-up](composition.md) also checks the
first two words of each generated ending.
