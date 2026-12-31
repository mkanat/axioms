# Reproduction and ledger guide

Use the [parent study](../README.md) and
[full paragraphs](../../corpus/articles/README.md). They supply the training
positions, cut lists, candidate replies, exposure checks, overlap flags and
literal suffix results. We used Python 3.14 on Linux, the standard library and a
C++20 compiler. The largest inputs are memory-mapped. Run the scans sequentially
on a machine with at least 7 GiB of memory available for this study. Allow
another 500 MiB of disk beyond the parent files. The first closest-site
comparison took about nine minutes per split on one CPU. Timings for the article
searches depended strongly on how much of the index was already in memory.

From the repository root run

```sh
sha256sum -c ai/training/recurrence/before.sha256
sha256sum -c ai/training/recurrence/issued.sha256
sha256sum -c ai/training/recurrence/rechecked.sha256
sha256sum -c ai/training/recurrence/structure/before.sha256
python3 -m unittest ai.training.recurrence.structure.test_structure ai.training.recurrence.structure.test_check
d=tmp/symbols/recurrence/structure
mkdir -p "$d"
g++ -std=c++20 -Wall -Wextra -Werror -O3 ai/training/recurrence/structure/nearest.cpp -o "$d/nearest"
for split in dev test
do
    python3 -m ai.training.recurrence.structure.collect "$split"
    python3 -m ai.training.recurrence.structure.search "$split"
    python3 -m ai.training.recurrence.structure.prefix "$split"
    "$d/nearest" tmp/symbols/encyclopedia/index tmp/symbols/recurrence/encyclopedia "$split" "$d/$split.nearest"
    python3 -m ai.training.recurrence.structure.score "$split" >"$d/$split.txt"
    python3 -m ai.training.recurrence.structure.absence "$split"
    cmp "$d/$split.prefix" "$d/$split.replay"
    python3 -m ai.training.recurrence.structure.returns "$split" >"$d/$split-returns.txt"
done
sha256sum -c ai/training/recurrence/structure/comparison.sha256
sha256sum -c ai/training/recurrence/structure/exact.sha256
g++ -std=c++20 -Wall -Wextra -Werror -O3 ai/training/recurrence/structure/exact.cpp -o "$d/exact"
for split in dev test
do
    "$d/exact" tmp/symbols/encyclopedia/index tmp/symbols/recurrence/encyclopedia "$split" "$d/$split.exact.tsv"
    python3 -m ai.training.recurrence.structure.contrast "$split" >"$d/$split-contrast.txt"
    python3 -m ai.training.recurrence.structure.audit "$split"
    python3 -m ai.training.recurrence.structure.masses "$split" >"$d/$split-masses.txt"
    python3 -m ai.training.recurrence.structure.changes "$split" >"$d/$split-changes.txt"
    python3 -m ai.training.recurrence.structure.reuse "$split" >"$d/$split-reuse.txt"
done
sha256sum -c ai/training/recurrence/structure/results.sha256
```

The primary writer and controls were frozen in the parent. We inspected its
development proposals, fixed our [comparison](plan.md) in
[before.sha256](before.sha256), then opened the completed test predictions. The
[checks](audit.py) and [second search](absence.py) are separate verification
scripts written after that freeze. We recorded [Exact first](comparison.md)
after seeing some other test results and before reading the closest-site
outputs. Its [additional controls](exact.md) came after those results.

## What the files mean

An input is `X P` and a moving answer is `D X E`. Both Xs are occurrences of one
Collection. A rule may still choose a literal answer with no such return. All
positions and IDs are zero-based, matching the parent study. All outputs listed
below live under `tmp/symbols/recurrence/structure` with a split prefix.

- [collect.py](collect.py) produces `.cases` for all Move and Step proposals
  that use X. The `step` field counts the number of tokens in D. The supporting
  observations are those voting for the entire chosen symbolic continuation at
  this step. `first` is their earliest training site. `nearest` is the one with
  smallest intervening change and `width` gives that minimum. The counts
  `same_length`, `same_x` and `equal_width` require an equal length for P,
  identical opening spellings, or opening Collections of equal length
  respectively. `.patterns` assigns each distinct query a number and contains
  the visible extent of the second X, lengths of X and P D and the spellings X,
  P D and E as IDs.
- [search.py](search.py) writes `.locations`, one row per distinct query. Each
  cell records the first supporting paragraph, token offset and Y width, or
  three negative ones. `middle` requires only P D and uses width zero. `both`
  requires Y P D Y. `whole` adds E and allows every possible width of Y in the
  paragraph. `lead` requires a match at the very start of an article. `short`
  limits width to five and `fixed` to the length of X. `lead_short` and
  `lead_fixed` impose both constraints. `changed` requires Y different from X.
  `same` requires Y identical to X. Both may hold in separate observations.
  `literal` checks the visible result through the cutoff, including a possible
  partial X. Spelling comparisons fold case.
- [prefix.py](prefix.py) produces `.prefix` in parent ledger order, one
  paragraph and offset of P or two negative ones. Within each training partition
  the search skips a longer sequence when an exact initial part is already
  absent. The whole-passage and prefix searches identify a literal triple among
  the required positions, then check the remaining positions directly. They
  never use triples to approximate a match.
- [nearest.cpp](nearest.cpp) writes `.nearest`, one entry per eligible opening.
  `gap` is the smallest change in P, `count` the number of sites with that
  minimum and `first` the earliest one. `plain` and `chosen` store the winning
  literal and moving site IDs. `votes`, `tied` and `step` describe the moving
  winner. The five complete answers are `first_move`, `raw`, `move`, `length`
  and `ends`. The last two have their own training site IDs. Unlike the count in
  `.cases`, all matching sites enter the comparison, including those with no
  return and those supporting a different answer.
- [score.py](score.py) joins these tables to the original replies and
  references. `.detail` records the diagnostic groups of each proposed X with
  six real tokens available. `.txt` gives the [development](dev.txt) and
  [test](test.txt) counts described below.
- [audit.py](audit.py) checks all positive witness records in the original text
  and independently recomputes a sample of votes in Python. It takes every 509th
  request starting with the first, and every 37th Nearest return. On this sample
  it also checks all the Exact first comparisons.
- [absence.py](absence.py) and [check.cpp](check.cpp) scan all training
  paragraph tokens sequentially. They check the first occurrence of every P D
  and search for every missing whole passage. The `.replay` file independently
  recovers the first position of each P for comparison with `.prefix`.
  Consecutive word pairs serve only to skip impossible matches. This second
  search reads the same tokenized paragraphs, spelling table and counts and uses
  no position lists, row offsets or triple lookups.
- [returns.py](returns.py) reports an exploratory check on overlapping cuts. The
  files [dev-returns.txt](dev-returns.txt) and
  [test-returns.txt](test-returns.txt) keep one attempt at each proposed (page,
  return start, X length). Within each group the first qualifying cut takes
  precedence, including mistakes. A frame here uses the first two and last three
  tokens of P D. The last columns count the distinct Xs and distinct frames
  among hits, frames with one hit, and the total hits of the ten most successful
  frames. The indented lines give hits and opportunities for the three frames
  with the most hits. The second table includes all qualifying cuts. It pairs
  the outcomes with each alternative to find successes and failures that would
  have changed.
- [exact.cpp](exact.cpp) reconstructs Exact first from visible positions. The
  `.exact.tsv` file has the parent's `row cut frame w b c`, counts
  `sites pages repeats` on the retained observations and
  `pool_sites pool_pages pool_repeats` on the original group. Each of
  `literal column move step` has a proposal and a `_vote` field with the count,
  tie flag, first contributing site and step. The two `after` controls apply the
  substitution only to the first contributor of the literal or column decision.
  The flag `exact` records whether a full P matched, `matched` gives the maximum
  L, and `first` is the first site in the retained group, independent of its
  vote.
- [contrast.py](contrast.py) requires agreement with the original decisions on
  every opening before reporting additional paired controls. The files
  [dev-contrast.txt](dev-contrast.txt) and
  [test-contrast.txt](test-contrast.txt) give each comparator's gains and losses
  **against the Exact first moving whole answer**. In those files the six method
  names in the previous bullet all use Exact first. `prefer` still uses the
  original procedure. The reporting group `inserted` uses the return decision of
  the respective comparison method, Nearest in the primary report and Exact
  first Move in the additional controls.
- [masses.py](masses.py) classifies complete returns by whether X is known,
  unseen but made entirely of familiar spellings, or contains a spelling absent
  from every training vocabulary. This exploratory check gives
  [development](dev-masses.txt) and [test](test-masses.txt) counts. On the
  `exact-first` lines all the controls except Suffix use the same sites as Exact
  first Move. The other lines use the original sites.
- [changes.py](changes.py) pairs all six-token outcomes of Prefer with Exact
  first. Group the changes by whether each rule used a symbolic return, even if
  X was cut short. These [development](dev-changes.txt) and
  [test](test-changes.txt) tables were added after the main comparison. A page
  can contribute to more than one group.
- [reuse.py](reuse.py) applies the whole-passage screen to Exact first after
  testing. Each moving vote supplies a first training site. Check its two
  occurrences of Y and the actual words D and E. If that site contains P too,
  the passage has a direct witness. If P was absent everywhere in the
  independent scan, the whole passage is impossible. Search all training
  paragraphs for the remaining queries. These have an occurrence of P elsewhere
  but no exact P in the original pool. Check each new whole witness in the text
  and scan again for any reported absence. The [development](dev-reuse.txt) and
  [test](test-reuse.txt) tables count each method's return proposals, including
  those supported by one vote. The initial four lines count all eligible
  openings including those near End. The table itself requires six real
  positions available.

## Read a primary report

For `all` and `all-clear` the reports give the total openings and matches at
each requested length. Each method keeps the ordinary suffix continuation where
it has no eligible frame. For the remaining comparisons the report covers only
eligible frames. The first-position and complete-reply counts allow End. The
other counts require enough real tokens left. `pages` counts articles with at
least one six-token opportunity. `changes`, `wins`, `losses` and pages with a
net gain or loss compare a method with `nearest` on six real positions. Totals
include ties settled by the earliest training occurrence.

In the method column, `first` takes the first site with minimum g, `raw` counts
literal replies among all such sites and `nearest` counts moving replies.
`hybrid` takes the original Prefer calls to Move and uses Nearest elsewhere.
`pick` uses the Nearest proposal when it has a return and two or more votes, and
Suffix otherwise. The group `first` takes the first eligible request on each
page before considering the number of positions left.

In the final table each line gives a writer and a subset of its return
proposals. Here `pages` also requires six tokens. The method itself supplies
`correct`. On Move and the Move calls in Prefer (`selected`), the next four
columns are Literal, After, Suffix and the suffix control that finds a new
origin after each step. On Step, substitute the column choices of the parent for
the first three. `nearest` uses the same closest moving answer throughout. The
last five columns give pages with any hit, hits on the first qualifying cut per
page for the writer and for the corresponding suffix control, distinct
five-token frames among hits and hits in the most common such frame. A frame
uses only two tokens after X and three before the cut. Many frames can be
different cuts in one repeated expression.
