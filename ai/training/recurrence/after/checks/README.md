# How much do ties and repeated votes change the continuation?

**Changing which tied proposal wins replaced 7,574 of 18,988 generated
continuations.** It had little effect on which procedure recovered more whole
answers. Counting only one vote per training page had even less effect. This
check applies to the words written **after** a return of the opening phrase X.

[What follows a return?](../plan.md) distinguishes a second X observed in an
article from one we have just written ourselves. On Observed, Prior takes the
literal continuation of the last words. On Generated, Prior keeps the training
positions that voted to write the first six tokens. Again takes a new vote from
aligned examples of an immediate return, falling back to Prior when evidence is
scarce. Whenever we had to generate X, every word leading up to it and X itself
had to be right to get any credit.

## Varying one decision

In the [sensitivity check](plan.md), hold X, its position, both alignments, the
original vote to write X and all literal suffix controls fixed. Change the votes
among the training positions after X. Under **All**, ties go to the earliest
training position. **Reverse** favors the latest position. **Early** and
**Late** keep either the first or last eligible site per training page in each
pool and break ties in favor of the earliest site left. Order by training row,
cut, then width of that row's opening.

Scores require all six **real** tokens after X. Of 2,889 Observed requests,
2,486 had room for six. Of 18,988 Generated requests, 15,698 had room and only
3,446 of these reached X correctly. Changed counts compare Again's words with
ordinary Again on all requests, including short endings and failures en route.
Gains and losses compare Again with Prior within each policy on the six-token
panel. Pages are counted by the sign of the net change, including all
overlapping cuts on the same page.

| Test      | Votes   | Changed | Prior | Again | Gains | Losses | Pages better / worse |
| --------- | ------- | ------: | ----: | ----: | ----: | -----: | -------------------: |
| Observed  | All     |       0 |   113 |   266 |   226 |     73 |             212 / 68 |
| Observed  | Reverse |   1,444 |   113 |   272 |   230 |     71 |             216 / 66 |
| Observed  | Early   |       0 |   113 |   266 |   226 |     73 |             212 / 68 |
| Observed  | Late    |       1 |   113 |   266 |   226 |     73 |             212 / 68 |
| Generated | All     |       0 | 1,006 | 1,004 |    21 |     23 |               12 / 9 |
| Generated | Reverse |   7,574 | 1,022 | 1,014 |    19 |     27 |              12 / 11 |
| Generated | Early   |       9 | 1,006 | 1,004 |    21 |     23 |               12 / 9 |
| Generated | Late    |      26 | 1,006 | 1,004 |    21 |     23 |               12 / 9 |

Among the six-token requests where **both** Prior and Again issued an answer
with no tie, Again gained 88 and lost 37 in 515 Observed trials. On 8,420
Generated trials, it gained six and lost six. A fallback can give both methods
the same ballot. On development the net changes on the full six-token panels
were +163 and −3, then +164 and zero after reversing ties. Restricting to one
vote per training page left both ordinary net changes intact.

### What actually helped?

- **Both the old and new alignments help to read an observed return.** Requiring
  a genuine return at the old origins (Keep) got 267 Observed endings against
  Again's 266. Reversing ties gave 272 each. Even skipping a span of the donor's
  width at the new origins (Length) recovered 259. Requiring the exact return
  after choosing those origins added seven under All and 14 under Reverse.
  Length itself uses origins selected with evidence of returns.
- **After generating X, pooling the original supporters beats following just the
  first.** With the ordinary ballot that gave 1,006 exact endings against 905,
  with 138 gains and 37 losses. Even without ties it gained 131 and lost 37.
  These supporters already agree on any positions after X inside the original
  six-token vote. The result also requires getting at least one later position
  right.
- **The smaller differences vary.** In Generated, Again and Length recovered
  1,004 each, with 17 gains and 17 losses. Reverse gave Again an 11-answer lead.
  On the old alignment, requiring an exact return (Same) instead of skipping a
  span (Span) lost eight net under All and gained four under Reverse. Taking one
  column at a time changed the same contrast to +8 and zero.

### A clue left outside the alignment

Consider test row 13,327, selected after checking the outcomes. The
[Bjerringbro FH](https://en.wikipedia.org/?curid=17735987) opening begins
`bjerringbro fh is a women's handball club`. Later the words
`currently , bjerringbro fh` give the writer a second occurrence of the name.
The test looks the same at three sites, Observed at cut 14 and Generated at cuts
13 and 14.

The chosen origins are `is a` and `, denmark . currently ,`. The earlier
`women's` lies between them. The renewed vote omits it. All six training
witnesses begin the answer with `competes in the`. Here are the last three
positions in order of the contributing sites in frame 14,336.

|      Site | Training opening                                                  | Remaining positions            |
| --------: | ----------------------------------------------------------------- | ------------------------------ |
| 6,161,816 | [Fredericia HK](https://en.wikipedia.org/?curid=17732962)         | `men's danish handball`        |
| 6,161,817 | [TMS Ringsted](https://en.wikipedia.org/?curid=17752667)          | `men's danish 1st`             |
| 6,161,818 | [Nordsjælland Håndbold](https://en.wikipedia.org/?curid=17757592) | `men's danish handball`        |
| 6,162,117 | [EH Aalborg](https://en.wikipedia.org/?curid=55590661)            | `women's damehåndboldligaen .` |
| 6,162,119 | [AGF Håndbold](https://en.wikipedia.org/?curid=55717599)          | `women's danish 1st`           |
| 6,162,120 | [Roskilde Håndbold](https://en.wikipedia.org/?curid=55717647)     | `women's danish 1st`           |

Two whole answers tie at two votes each. By column, the fourth position ties
three to three. Both ordinary choices produce `men's danish handball`. Both
reversed choices recover `women's danish 1st`. Neither tie rule consults the
explicit clue. The example uses tokenized and case-folded text from Wikipedia
contributors in the [November 2023 snapshot](../../../corpus/README.md).

## Independent replay

We [recreated the requests](inventory.py) from the raw held-out introductions
and the [original ballots](../../plan.md). The earlier
[audit](../../checks/README.md) checked those ballots and the representation of
the raw training leads. Our [replay](replay.cpp) derives counts, row boundaries
and training positions directly from the integer token stream. For every request
it tries all admissible original widths and checks the new origin with the
chosen width. The earlier frame table supplies ordinal numbers and counts for
comparison. The replay has no access to its site lists or its voting code.

| Split       | Original ballots | Observed | Generated | Candidate frames | Supported | Training sites |
| ----------- | ---------------: | -------: | --------: | ---------------: | --------: | -------------: |
| Development |          274,823 |    2,945 |    19,307 |           60,508 |    14,977 |     11,984,234 |
| Test        |          271,011 |    2,889 |    18,988 |           59,035 |    14,716 |     11,414,583 |

A candidate frame here consists of the two tokens after the opening and the
three just before the cut. Even those failing the support requirement are
counted. Whole choices, individual column choices, ties, vote counts and source
IDs all matched for every request. On test, 337,312 of 650,700 original
supporting votes used a different width from X, across 13,753 Generated
requests. A single site can vote on several requests.

A [separate check](literal.cpp) replays the unchanged suffix controls. For each
training page, consider the longest final Collection shared with the request at
any site. The third-largest such length across pages gives the longest supported
alignment. Start by looking up the final three positions in the shared
occurrence index, then compare the earlier ones directly. When fewer than three
pages fit, try two positions and then one. The inventory also covers
abstentions, early End, choosing a whole reply, taking one column at a time, and
aligning again after each emitted word. This further check followed the
sensitivity comparison. All 44,129 prompt records, continuations and evidence
rows matched byte for byte across the two splits.

The [development](dev.txt) and [test](test.txt) tables include all
[score comparisons](score.py). The first block sums training witnesses across
requests. A changed origin means the second cut moved or the lengths of the two
anchors changed among successful realignments. In the score blocks `one`
includes End. A row ending in `_untied` compares two issued answers that each
had a unique winner, including at every column for the column variants. Distinct
pages can still share the same phrasing.

## Reproduction

Run from the repository root after the main and post-return writers, with Python
3.12 or later and a C++20 compiler. Allow 3 GiB of memory and 120 MiB of
additional space. The [fixture](test_replay.py) only needs Python and the
compiler.

```sh
set -e
code=ai/training/recurrence/after/checks
raw=tmp/symbols/encyclopedia/index
frames=tmp/symbols/recurrence/encyclopedia/frames
after=tmp/symbols/recurrence/after
out=$after/checks
mkdir -p "$out"
python3 -m unittest ai.training.recurrence.after.checks.test_replay
for name in replay literal
do
    g++ -std=c++20 -O3 -Wall -Wextra -Werror "$code/$name.cpp" -o "$out/$name"
done
for split in dev test
do
    python3 -m ai.training.recurrence.after.checks.inventory "$split"
    "$out/replay" "$raw/text" "$frames" "$after" "$split" > "$out/$split.txt"
    for kind in observed generated
    do
        cmp "$out/$split.$kind.initial" "$out/$split.$kind.prev"
        cmp "$out/$split.$kind.next" "$after/$split.$kind.next"
    done
    "$out/literal" "$raw" "$after" "$split"
    for ext in ends suffix.tsv suffix.evidence
    do
        cmp "$out/$split.$ext" "$after/$split.$ext"
    done
    python3 -m ai.training.recurrence.after.checks.score "$split" > "$out/$split.scores"
    cat "$out/$split.txt" "$out/$split.scores" | cmp - "$code/$split.txt"
done
sha256sum -c "$code/before.sha256" "$code/results.sha256"
```
