# Checking where a continuation came from

After a writer says `and`, which `and` in the source should it use? A
[fresh alignment](restart.md) recovered one question it had skipped. Doing this
after every position lowered exact recovery in all 30 writing directions.
Allowing one backward move in a restricted case gained **585 exact six-position
continuations in 2,921,445** held-out openings. The effect was small. Repeating
that intervention was unreliable.

[Writing through mistakes](rolling.md) also exposed omissions. In one case
realigning on a comma skipped two family names, and the writer repeated the same
five positions four times before reaching End.

The [other worked examples](examples.md) trace how a learned correspondence
uncovered `soweth` ↔ `sows` in a new training interval and how the same `let` ↔
`may` relation helped and hurt in one passage. Removing one training row or one
inferred origin at a time shows what each result depended on.

These are checks of the [paired writing experiment](../README.md). The
[paper](../../../../symbols.md) provides the interpretation in terms of Mass,
Meaning and Mobility. The [specific procedure](../procedure.md) supplies the
rules tested here. Agreement between implementations cannot establish that an
observed exchange preserves Meaning.

## Three checks independent of the main writer

**Rebuild inputs.** [audit.py](audit.py) reads the original token files from the
[six English editions](../../../corpus/editions/README.md), folds case, projects
words only for the punctuation control and reconstructs every paired training
row and every request in the checks below. Each request contains exactly the
complete source, a tab and the visible opening. Empty openings require only the
source file. For the new authored passages it recreates both directions and both
opening lengths from the original pairs. Each direction uses a fresh process and
only its own training pairs.

**Rebuild the decisions.** [replay.cpp](replay.cpp) and [replay.hpp](replay.hpp)
include no code from the main writer. The checker enumerates runs of identical
Masses on every diagonal of the two texts. It works through a stack of
unresolved intervals, forms tentative partners using distinct row counts in both
directions, and divides the raw training rows again. At an opening it finds all
selected anchors and keeps the rightmost. It compares each eligible training
occurrence directly to the available words. It groups them by longest agreement,
then adds the next shorter agreements until the chosen rule has enough evidence.
It keeps the earliest chronological occurrence of each winning proposal.

This also checks training totals after each pass. All **37 fields** of every
sampled response must agree, including the five
[additional controls](baselines.hpp). The complete ASV-to-BSB recount checks all
32 other fields at every cut. Those include both principal writers, all recorded
source offsets and the entire Strong decision record, down to the first witness
number, number of votes, eligible population and depth.

**Rebuild the emitted text.** For every recorded Strong decision, including all
requests outside the vote samples, [sites.cpp](sites.cpp) uses the same
independent enumerator to reconstruct the training intervals in chronological
order. Given a recorded witness, it checks both widths, membership at the
reported depth, complete source agreement and the already visible part of the
target interval. It verifies cursor advancement, output length, fallback
records, terminal behavior, change counts and the Copy, Initial and Limited
controls. It reproduces the text directly from the witness or the source. This
pass checks eligibility. The separate recount above establishes which proposal
wins.

## Coverage

All three checks agreed wherever run. The full step reconstruction covered
**9,858,289 requests and 60,071,288 steps**, including 2,334,197 fallbacks.
Counts describe overlapping observations of the same texts.

| Input                                           | All requests | Strong steps reconstructed |             Recounted with all controls |
| ----------------------------------------------- | -----------: | -------------------------: | --------------------------------------: |
| [Development openings](results/dev-sites.txt)   |    2,695,955 |                 15,155,822 |        [15,645](results/dev-sample.txt) |
| [Development Start](results/dev-sites.txt)      |       99,810 |                  2,737,050 |          [2,460](results/dev-start.txt) |
| [Test openings](results/test-sites.txt)         |    3,727,525 |                 20,830,772 |       [21,445](results/test-sample.txt) |
| [Test Start](results/test-sites.txt)            |      134,400 |                  3,747,648 |         [3,300](results/test-start.txt) |
| [Test words only](results/test-words-sites.txt) |    3,200,215 |                 17,593,795 | [19,350](results/test-words-sample.txt) |
| [Authored transfers](results/probes-sites.txt)  |          384 |                      6,201 |         [384](results/probes-start.txt) |

The natural text checks cover all 30 directions. Within each direction, number
rows and cuts from zero in file order. Take every 251st nonempty opening, the
six-position opening of every 41st row where available, and the entire visible
row at row numbers congruent to one modulo 41. At Start take every 41st row.
These are deterministic checks of behavior, with extra coverage of long writing
and End. The new authored checks use all 96 pairs in both directions at both
Start and cut six.

The additional complete ASV-to-BSB counts include the sampled openings. They
cover [83,999 development cuts](results/dev-complete.txt) and
[115,682 test cuts](results/test-complete.txt).

## A counted change can leave the words untouched

Take the exchange `runs` → `quickly runs`. Suppose the visible opening already
ends with `quickly`. The proposal is changed, but the only remaining word is
`runs`. Copying the next source word also gives `runs`. The
[short fixtures](test_sites.py) include this case and a clipped expansion.

On the main held-out openings, Strong chose 3,071,398 changed proposals. Of
those, 190,696 straddled the opening and 93,758 were clipped at the writing
limit. In 94,739 the visible new fragment matched copying the same number of
positions from the current source cursor. Of these, 94,239 were partial
proposals.

| Count on the 3,727,525 held-out nonempty openings                                 |  Openings |
| --------------------------------------------------------------------------------- | --------: |
| At least one marked change                                                        | 2,011,355 |
| A change was marked but the full answer equaled Copy                              |    52,537 |
| At least two marked changes                                                       |   724,603 |
| At least two marked changes whose visible fragments differed from copying locally |   695,690 |
| At least two marked changes and a different full answer from Limited              |   724,557 |

The distinction matters whenever a decision crosses the supplied opening or the
end of the requested span. A length change can also affect subsequent positions
even if the immediate fragment agrees. The main exact comparison uses actual
outputs.

In the step tables, `changes` counts proposals and `changed` counts affected
openings. `matches` and `partial_matches` use the current source cursor.
`repeated`, `repeat_distinct` and `later` correspond to the final three rows
above. `unmarked` counts disagreements with Copy despite no recorded change. The
vote tables give separate diagnostics. `ties` counts tied moves actually written
by Direct. `long` counts openings of zero or six positions. `end` counts answers
reaching End. `partial` counts changes crossing either limit, and `same` checks
equality at the same offset _inside_ the paired interval. When the prefix
contains part of the exchange, this offset can differ from the current source
cursor.

## Reproduction

To write a single example, [try a continuation](restart.md#try-a-continuation).
To repeat the checks, use Python 3.12 or later and a C++20 compiler. Run from
the repository root after generating the [main ledgers](../README.md). The tests
themselves work without the corpus.

```sh
d=ai/training/editions/write/checks
x=tmp/symbols/editions/write/checks
mkdir -p "$x"
python3 -m unittest discover -s "$d"
{ cat "$d/replay.hpp"; tail -n +2 "$d/replay.cpp"; } | sha256sum -c "$d/frozen.sha256"
python3 -m ai.training.editions.write.checks.audit dev
python3 -m ai.training.editions.write.checks.audit dev.start
python3 -m ai.training.editions.write.checks.audit test
python3 -m ai.training.editions.write.checks.audit test.start
python3 -m ai.training.editions.write.checks.audit probes.start
python3 -m ai.training.editions.write.checks.audit dev asv-bsb --complete
python3 -m ai.training.editions.write.checks.audit test asv-bsb --complete
python3 -m ai.training.editions.write.checks.sites dev --also-start
python3 -m ai.training.editions.write.checks.sites test --also-start
python3 -m ai.training.editions.write.checks.sites probes.start
python3 -m ai.training.editions.write.checks.routes
python3 -m ai.training.editions.write.checks.totals
```

The checker was recorded in [frozen.sha256](frozen.sha256) before the first
held-out ledger check. The evidence enumerator was subsequently moved to a
header for the additional checks. Concatenating it with the command body, as
above, verifies the original bytes. The later exploratory comparisons have
[their own checksums](restart.sha256).

For the lexical-only test, the commands accept the 30 direction names as
additional arguments.

```sh
set -- $(python3 - <<'PY'
from itertools import permutations
from ai.training.editions.write.checks.audit import EDITIONS
print(*(a + "-" + b + "-words" for a, b in permutations(EDITIONS, 2)))
PY
)
python3 -m ai.training.editions.write.checks.audit test "$@"
python3 -m ai.training.editions.write.checks.sites test "$@"
```

[Totals](results/totals.txt) include a check of the original Strong counts
against the main study. [The restart comparison](restart.md) gives its own
commands and a separate check by generating the text directly.
