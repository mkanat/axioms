# Try a continuation

From the repository root, give [the command](../suggest.py) one paragraph per
line. Leave the last paragraph unfinished. By default it uses only the supplied
text. The output preserves token positions, including spaces around punctuation.
`<paragraph-end>` means the procedure chose to stop.

For one result use `--emit` with a method name. Try `copy`, `reuse` and `split`
to see what happens when the original source is copied, its changed intervals
are transferred, or internal positions in equally long intervals are transferred
too. The [partial repetition example](../results/COMPONENTS.md) shows a case
where that third choice matters. Compare `single` for the strongest earlier
source with `agreement` for a vote among sources, or use `through_end` for a
vote on the entire remaining paragraph.

## Use the last word you wrote

```sh
printf '%s\n' \
  'A road from Vale will end at Vale station.' \
  'A branch can end at Bayside central square.' \
  'A road from Bayside will end at' |
  python3 -m ai.training.parallel.articles.suggest --feedback
```

The first paragraph supplies `Vale` in two positions. Matching the two openings
puts `Bayside` where `Vale` stood. The whole-ending transfer proposes
`Bayside station . <paragraph-end>`. After `Bayside` has actually been written,
`end at Bayside` also occurs in the second paragraph. The one-position
realignment follows that paragraph and produces
`Bayside central square . <paragraph-end>`. This is an invented example showing
the consequences of changing the origin. The prompt does not establish which
place the road really reaches.

Replace `--feedback` with `--emit through_end` or `--emit one_again` to print
just that token sequence. The complete report shows all
[feedback procedures](../feedback/README.md), how often the plan changed and
which earlier paragraph was selected at each source change. Both the paragraph
numbers and generated-position numbers here start at one.

The [main study](../PLAN.md) requires a specific recurrence and alignment. Add
`--broader` to admit any earlier opening with the same three final positions.

```sh
printf '%s\n' 'We go to the coast.' 'They go to the' |
  python3 -m ai.training.parallel.articles.suggest --broader --emit agreement
```

The result is `coast . <paragraph-end>`. The report distinguishes the recurrence
and ordered alignment tests. In this example both are false. The
[broader study](../breadth/README.md) measures the effect of these choices
specifically after ten positions. The demonstration allows 4 through 64 visible
positions and looks back up to 16 paragraphs.

## Use the article training index

Further commands need the
[prepared articles](../../../corpus/articles/README.md) with the training lookup
and four position indices, Python 3.12 or later and `g++` with C++20 support. We
used Python 3.14 on Linux. Use the same Unicode version for indexing and
retrieval. `--direct` also works with just one line. When the selected
earlier-row rule is inactive, `confirmed` and `together` leave the whole direct
answer unchanged. With `--broader`, any final three-position match activates
that branch.

```sh
printf '%s\n' 'The exhibit is on display at the Cradle of Aviation Museum in' |
  python3 -m ai.training.parallel.articles.suggest --direct
```

Both [direct procedures](../literal/PLAN.md) return `garden city , new york .`.
The longest qualifying training suffix contains ten positions. The whole
sequence occurs after it three times in four observations, with the earliest
witness on [article 14906673](https://en.wikipedia.org/?curid=14906673). The
greedy method realigns after each token. The alignment widths grow from ten to
eleven and twelve. The complete displayed sequence is a training occurrence. The
text of the example opening is illustrative.

```sh
printf '%s\n' \
  'Peabody is served by numerous AM and FM radio stations of the Wichita-Hutchinson listening market area, and satellite radio.' \
  'Peabody is served by over-the-air ATSC digital TV of the Wichita-Hutchinson' |
  python3 -m ai.training.parallel.articles.suggest --direct
```

The three-position match in the earlier paragraph supplies
`listening market area , and satellite`. Both direct methods match ten positions
and propose `viewing market area , cable tv`. There are 13 occurrences of the
suffix, all followed by that proposal. At least two training articles have it.
The earlier proposal has no witness after this longer suffix. The `confirmed`
rule therefore switches to the direct answer. The first direct witness is on
[article 114444](https://en.wikipedia.org/?curid=114444).

## Use a transferred word as a new training origin

```sh
printf '%s\n' \
  'Schlossberg (Brandenburg), a hill in Brandenburg, Germany' \
  'Schlossberg (Graz), a hill in' |
  python3 -m ai.training.parallel.articles.suggest --training --direct
```

Earlier-row agreement gives `Graz , Germany <paragraph-end>`. With `--training`
the program looks for signed placements around the old and new origins. It
excludes **all** training paragraphs containing `a hill in`. For the frame
`in Brandenburg , X <paragraph-end>`, Germany accounts for 41 of 45
spelling-page pairs. In the corresponding frame with Graz, Austria accounts for
all 18. Even after dropping the leading `in`, neither crossed placement occurs.
The [two-page procedure](../reciprocal/README.md) therefore proposes
`Graz , Austria <paragraph-end>`.

The direct whole and greedy methods here give `hesse , germany <paragraph-end>`
and `the english lake district <paragraph-end>`, respectively. Both align on
five positions, the same length as the earlier paragraph. The combined procedure
keeps the reciprocal change. Replace both flags with `--emit together` for that
answer alone.

These selected illustrations use shortened and tokenized text adapted from
English Wikipedia contributors on
[Peabody](https://en.wikipedia.org/?curid=114719) and
[Schlossberg](https://en.wikipedia.org/?curid=3679501) in the
[November 2023 snapshot](../../../corpus/README.md), under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The suggestions
are observations of that corpus. They are not verified facts.

## What is checked

- On every 61st request starting with the first, we supplied the earlier
  paragraphs and opening to the demonstration again. Its copy, interval
  transfer, split transfer, single source, agreement and complete ending all
  matched the recorded forecasts on 487 development and 525 test requests.

- The [interactive direct reader](lookup.cpp) accelerates short requests by
  looking up known suffixes and verifying each token in order. It uses the
  longest suffix up to twelve positions seen in two training paragraphs, with
  the same three-, two- and one-position fallbacks as the batch reader. It
  counts every occurrence, resolves ties by the earliest corpus position and
  stops at six tokens or End. An unseen final token yields an empty direct
  answer.
- The [display code](direct.py) re-reads the whole answer in the original
  article. Its training paragraph and cut are absolute zero-based coordinates
  within the training split. Page counts in the switch test stop at two. A null
  count means the competing suffix or proposals failed the earlier tests.
- We [compared](verify.py) the two direct answers and initial widths with the
  [independent batch calculation](../literal/README.md) on 52 development
  openings, four at every width from zero through twelve. All agreed. At widths
  one and two the check used final tokens of at least eight characters to avoid
  particularly large requests. The [small tests](test_live.py) compare the
  counts, first whole witness and every greedy step with exhaustive enumeration.
- The direct reader compiles on demand, uses temporary files in
  `tmp/symbols/parallel-articles/live/` and maps all four indices. The three
  training examples took about 3 to 9 seconds each with warm files and roughly 1
  GiB of resident memory. A common short suffix can touch much more of the
  indices, take much longer and use several GiB of temporary space. Progress
  goes to standard error. No run modifies the
  [frozen experiment](../freeze.sha256).

```sh
python3 -m unittest ai.training.parallel.articles.live.test_live
python3 -m ai.training.parallel.articles.live.verify
```

The second command also needs the development requests and direct forecasts
created during [reproduction](../REPRODUCE.md).
