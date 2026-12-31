# Direct continuations using only the current opening

The [plan](PLAN.md) fixes four comparisons for the
[article experiment](../README.md). A matching symbol is a casefolded token in
the [training index](../../../corpus/articles/README.md). The opening of the
current paragraph is the only text supplied to the counter. Request identifiers
are reattached after prediction.

The starting point is
[alignment by Mass](../../../../symbols.md#alignment-by-mass). Fix the last
visible Mass at zero and require agreement at consecutive negative positions.
The paper's
[position counts](../../../../symbols.md#2-similarity-by-set-of-positions) give
a column at +1. We also count contiguous observed Collections extending from +1
to End or +6. Taking the most frequent observation, deciding ties and choosing
the width are experimental choices. They require no judgments of Meaning. A
witness is one occurrence in a training paragraph matching all the specified
positions.

| Rule       | Visible positions required                                 | How it continues                                 |
| ---------- | ---------------------------------------------------------- | ------------------------------------------------ |
| `greedy3`  | Last three                                                 | Take the most frequent token at +1, then realign |
| `greedy12` | Longest extension up to twelve witnessed in two paragraphs | Same, reassessing the width each time            |
| `whole3`   | Last three                                                 | Take the most frequent complete observed ending  |
| `whole12`  | Longest extension up to twelve witnessed in two paragraphs | Same                                             |

All four share the same fallback to two tokens, then one, then an empty
prediction. An empty prediction is a miss. End is an actual observation. All
ties go to the earliest training occurrence. An ending runs through
`<paragraph-end>` or the sixth position, whichever comes first.

Consider three of the artificial rows in [test_run.py](test_run.py).

> At sunrise we saw the bright red kite.
>
> A dog chased the bright red fox.
>
> A child followed the bright red fox.

After `At sunrise we`, both whole rules give `saw the bright red kite .`. The
greedy rules also reach `the bright red`, where two rows continue with `fox` and
one with `kite`. Their six-token proposal `saw the bright red fox .` never
appears intact.

Another check starts with `At the old`. Both greedy rules produce `mill`. Three
rows containing `the old mill` continue with `lay` and two with `stood`. Both
rows containing the longer `at the old mill` continue with `stood`. The greedy
rules now part ways. Each resulting ending occurs intact, but only one after the
original opening. The [audit](audit.py) counts both kinds of evidence.

## What changes after the first token?

The two greedy rules started with the same suffix on **8,341 test openings**.
They necessarily chose the same first token. Subsequent realignment changed the
resulting sequence 5,876 times. Of the 5,001 cases where both rules reached six
tokens without End, only `greedy12` kept a witness for the entire answer after
the starting suffix in 2,156 cases. Only `greedy3` kept one in a single case.
Throughout the tables, **Six** excludes any ending containing End. Punctuation
counts as tokens.

There is a simple reason to expect this effect. Before the sixth choice, the
shared starting suffix and all five generated tokens together occupy at most
eight positions. As long as this sequence still has witnesses in two paragraphs,
`greedy12` can retain every one of those positions. Its next choice must then
have at least one joint witness. The three-position rule starts dropping earlier
positions as soon as they fall outside its window. Even the longer rule can lose
a witness when a generated sequence occurs in only one paragraph and the next
alignment shortens.

| Split       | Length | Openings | Different | Both witnessed | Only `greedy3` | Only `greedy12` | Neither |
| ----------- | ------ | -------: | --------: | -------------: | -------------: | --------------: | ------: |
| Development | All    |    7,817 |     5,909 |          2,103 |             55 |           3,611 |   2,048 |
| Development | Six    |    4,704 |     4,191 |            494 |              7 |           2,736 |   1,467 |
| Test        | All    |    8,341 |     5,876 |          2,643 |             40 |           3,091 |   2,567 |
| Test        | Six    |    5,001 |     4,044 |            996 |              1 |           2,156 |   1,848 |

**Checking the scope after seeing the results.** The single case favoring
`greedy3` in that last row has the suffix `{ sub` and mostly punctuation in the
two answers. The 5,001 requests have just 2,648 distinct starting suffixes.
Keeping the first request per distinct suffix and requiring `str.isalpha()` for
every token of the suffix and both six-token answers leaves only 239 test cases.
Among these, 42 had witnesses for both answers, 81 for `greedy12` alone, none
for `greedy3` alone and 116 for neither. The corresponding development counts
were 36, 86, 0 and 103 over 225 distinct suffixes. This extra check still
includes names and cannot assess fluency.

The first two development disagreements with a shared three-token origin and
entirely alphabetic tokens in both that origin and both six-token answers come
from the same paragraph. They illustrate what the evidence means.

| Visible suffix          | `greedy3`                | `greedy12`                      |
| ----------------------- | ------------------------ | ------------------------------- |
| every partially ordered | set is a set of three    | set can be viewed as a          |
| can be extended         | to the end of the season | to a continuous function on the |

In row 115 at cut 6, the `greedy3` answer is absent everywhere in training. At
cut 25 its answer appears after `be extended`, with no witness after
`can be extended`. Both `greedy12` answers appear after all three visible
positions. Their presence alone cannot tell us whether the original author
intended either continuation.

## How often do these rules assemble a new sequence?

The counts use 3,559,279,376 training tokens. The parent experiment selected
openings where earlier paragraphs in the article already give a possible
alignment. Overlapping openings from the same article can contribute many times.
Each rule issued 31,953 proposals on 32,005 test requests and 29,632 on 29,652
development requests. The shared misses were openings whose last token never
occurred in training.

On test, `greedy3` assembled a sequence absent everywhere in training in
**14.4%** of its proposals. For `greedy12` that figure was **5.9%**. Either rule
can also recombine positions from different rows into a sequence that happens to
occur elsewhere.

| Split       | Rule       | Length | Issued | With initial suffix | Only elsewhere | Absent |
| ----------- | ---------- | ------ | -----: | ------------------: | -------------: | -----: |
| Development | `greedy3`  | Any    | 29,632 |              12,827 |         13,362 |  3,443 |
| Development | `greedy12` | Any    | 29,632 |              21,202 |          6,509 |  1,921 |
| Development | `whole3`   | Any    | 29,632 |              29,632 |              0 |      0 |
| Development | `whole12`  | Any    | 29,632 |              29,632 |              0 |      0 |
| Development | `greedy3`  | Six    | 18,592 |               5,454 |          9,833 |  3,305 |
| Development | `greedy12` | Six    | 20,326 |              13,316 |          5,281 |  1,729 |
| Development | `whole3`   | Six    | 14,148 |              14,148 |              0 |      0 |
| Development | `whole12`  | Six    | 17,700 |              17,700 |              0 |      0 |
| Test        | `greedy3`  | Any    | 31,953 |              13,804 |         13,532 |  4,617 |
| Test        | `greedy12` | Any    | 31,953 |              22,860 |          7,207 |  1,886 |
| Test        | `whole3`   | Any    | 31,953 |              31,953 |              0 |      0 |
| Test        | `whole12`  | Any    | 31,953 |              31,953 |              0 |      0 |
| Test        | `greedy3`  | Six    | 20,409 |               6,293 |          9,705 |  4,411 |
| Test        | `greedy12` | Six    | 21,777 |              14,156 |          5,890 |  1,731 |
| Test        | `whole3`   | Six    | 15,408 |              15,408 |              0 |      0 |
| Test        | `whole12`  | Six    | 18,742 |              18,742 |              0 |      0 |

Absence means the exact casefolded sequence, including any predicted End, never
appears in this training text. The two greedy rules assemble new sequences using
only observed positions. This can also produce mistakes. All whole proposals
must be witnessed by construction, and the reverse scan checked that condition
independently. Author agreement is measured in the
[article study](../README.md).

### Initial alignment widths

At the first choice, these are the numbers of training positions matching the
requested origins. Each position counts once per width even when many openings
share that origin. The same position can appear at different widths for
different openings, so the columns overlap.

| Split       | Three tokens | Two-token fallback | One-token fallback |
| ----------- | -----------: | -----------------: | -----------------: |
| Development |  148,390,895 |         94,686,813 |        771,096,203 |
| Test        |  145,003,129 |        106,166,910 |        846,808,074 |

The distribution below counts openings, including those without any training
witness.

| Width | Development local | Development extended | Test local | Test extended |
| ----- | ----------------: | -------------------: | ---------: | ------------: |
| Miss  |                20 |                   20 |         52 |            52 |
| 1     |               264 |                  264 |        422 |           422 |
| 2     |             1,506 |                1,506 |      1,857 |         1,857 |
| 3     |            27,862 |                6,047 |     29,674 |         6,062 |
| 4     |                 0 |                5,079 |          0 |         5,384 |
| 5     |                 0 |                4,578 |          0 |         4,928 |
| 6     |                 0 |                3,584 |          0 |         3,931 |
| 7     |                 0 |                2,448 |          0 |         2,609 |
| 8     |                 0 |                1,514 |          0 |         1,752 |
| 9     |                 0 |                1,103 |          0 |         1,095 |
| 10    |                 0 |                  704 |          0 |           867 |
| 11    |                 0 |                  430 |          0 |           592 |
| 12    |                 0 |                2,375 |          0 |         2,454 |

## Reproduction

From the repository root with Python 3.12 or newer and a C++20 compiler, first
check against a direct enumeration of small rows. The check includes ties,
separate vocabularies, read boundaries and repeated occurrences in a single
paragraph.

```sh
python3 -m unittest ai.training.parallel.articles.literal.test_run
```

After preparing the four article indices and the parent experiment's saved
requests, run both steps with the chosen split. Repeat with `--split test` for
the held-out openings.

```sh
python3 -m ai.training.parallel.articles.literal.run --split dev
python3 -m ai.training.parallel.articles.literal.audit --split dev
```

On 2026-12-31, replaying the full development run with the frozen program
reproduced the proposals and initial widths byte for byte after changes to
temporary grouping and sorting. The replay took about 24 minutes with peak
resident memory near 1.45 GiB. Allow space for temporary files, especially when
a one-token fallback asks for every occurrence of a punctuation mark.

The default scratch directory is `tmp/symbols/parallel-articles/literal/`. For a
split named `dev` the files are

- `dev.tsv` for each request's row, visible cut and four proposed endings.
- `dev.widths.tsv` for the initial local and extended widths. Zero indicates a
  missing origin.
- `dev.support.tsv` for every issued proposal. `anywhere` counts appearances of
  the complete ending by itself. `anchored` also requires the chosen visible
  suffix. `retained` is the largest number of positions in that suffix still
  witnessed with the ending, or −1 if the ending itself is absent. End is
  included when predicted and marks a nonempty paragraph's boundary.

The files are plain tab-separated text. Preserve trailing empty fields and treat
quotation marks as literal symbols, for example by splitting each line with
`line.removesuffix("\n").split("\t")`.

[The counter](count.cpp) translates shard codes by spelling and walks the
training text in corpus order. It counts shared suffixes once per occurrence,
regardless of how many requests share them. The first scan for each width spools
complete observed endings into temporary partitions by origin and sequence. Each
equal sequence at a given origin reaches one partition. Counting compares all
six positions exactly. The partition assignment never decides whether two
sequences match. Later scans use the generated tokens as additional visible
positions. The audit starts from the opposite end of each proposal and checks
all its contiguous suffixes.
