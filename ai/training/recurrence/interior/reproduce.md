# Replaying the interior comparisons

The archived [plan](plan.md) refers to
[3. Changing the Origin](../../../symbols.md#3-changing-the-origin). The
numbered link here corrects the section shortcut while preserving the recorded
plan and its checksum.

Use a little-endian host, Python 3.14 standard library and a C++20 compiler.
Before running, prepare the [original 2023 continuation study](../reproduce.md)
and [alignment comparison](../structure/reproduce.md) including the article
exposure tables, `.exact.tsv` and `.replay`. Include the
[single-occurrence comparison](../single/README.md#replay) for `.one` and the
[renewal study](../after/README.md#reproduce) for the later prompts and votes.
We kept both development and test files. Allow about 500 MiB additional storage
and at least 3.5 GiB available memory for sequential replay. Timings depend on
the training index cache. We needed several minutes per split.

From the repository root run

```sh
set -e
a=ai/training/recurrence/interior
t=tmp/symbols/recurrence/interior
sha256sum -c "$a/before.sha256"
python3 -m unittest ai.training.recurrence.interior.test_interior
for split in dev test
do
    python3 -m ai.training.recurrence.interior.request "$split"
    python3 -m ai.training.recurrence.interior.audit "$split" > "$t/$split-audit.txt"
    python3 -m ai.training.recurrence.interior.report "$split" > "$t/$split-report.txt"
    python3 -m ai.training.recurrence.interior.report "$split" --post > "$t/$split-after.txt"
    python3 -m ai.training.recurrence.interior.origins "$split" > "$t/$split-origins.txt"
    for name in report origins after audit
    do
        cmp "$t/$split-$name.txt" "$a/$split-$name.txt"
    done
done
sha256sum -c "$a/development.sha256"
sha256sum -c "$a/results.sha256"
```

[Request assembly](request.py) separates prefix production from scoring. The
[writer](inside.cpp) and [comparison rules](compare.hpp) use only the training
data, visible positions, frame decisions and suffix width. The all-cut results
in the [summary](README.md) are additions to the `one longer_return` entries of
the single-occurrence study on the same source. Add the difference between `tie`
and `edge` in the `eligible` panel or the `clear` panel as appropriate.

The [Python checks](audit.py) directly superimpose each sampled pair,
reconstruct the original pool, and repeat the vote on every 317th stored opening
and every 23rd post-return request, including the first. The
[test check](test-audit.txt) covered 391 prefix requests with 2,205,224 original
training positions, 112 observed returns with 6,240 positions and 791 generated
returns with 39,096 positions. The [fixtures](test_interior.py) also compare 192
artificial ballots with returns of different widths, responses ending early,
repeated words, unequal aligned intervals and overlapping edges.

## How to read the evidence

- `.prefix` stores the ordinal among the original requests, row, visible count,
  frame, width w, B and C lengths, W, initial support, L, retained support,
  earlier winning witness and the visible tokens. It skips requests with a
  single witness or guaranteed empty J. `.observed` and `.generated` have the
  same format where Renew is available, with W, L and retained support set to
  zero. In these rows visible positions extend to the start of the return.
- The corresponding `.votes` files contain ordinals and coordinates, L, left and
  right trim widths a and z, and length of J. Each remaining field gives the
  number of contributing sites after restriction, support for the winning
  proposal, tie flag and first supporter. `.prefix.tied` retains the ordinal and
  all surviving site identifiers for every tie with a nonempty J before the
  switch between aligned votes and One. `.changes` indexes openings where
  exactly one of Tie and Edge gets the six right.
- In [development](dev-report.txt) and [test](test-report.txt) counts the
  `panel` line gives requests, counts with two, three and six tokens left, the
  number with six and any previous generation correct, and pages with at least
  one six-token opportunity. For each rule the first five columns count first
  positions including End, two, three and six real tokens, then the whole reply
  through six or an earlier End. The next five measure six-token changes against
  Edge, gains, losses, pages with a net gain and pages with a net loss. The last
  five repeat this at the first position. Lines beginning `pair` compare the two
  named rules directly.
- `eligible` fixes the choice between One and the aligned vote. `independent`
  instead lets the new winner decide whether X returns when testing that choice.
  `unrestricted` uses the aligned vote even where One would have won. `inside`
  requires a positive J and competing sites while using aligned votes. Subsets
  include `sole` or `tie` for whole proposals, `literal` or `returned` for
  Edge's chosen training witness, `singleton` or `repeated` for the support of
  each co-leader, `deep` for J of at least three positions, `far` for z of at
  least twelve and `same_edges` for a + z = L. `absent` requires P absent from
  training articles. `unseen` checks absence of the author's six.
- In these reports `both` means using S and agreement at the two original
  origins **before** the whole vote. `tie` uses that comparison among leading
  proposals only. `column` considers the number of supporters for the first one,
  two, three, four and five positions of each leading proposal in that order. It
  counts support among all retained votes.
- The [origin reports](test-origins.txt) use only actual decisions on ties with
  all six positions left. `available` counts answers present anywhere in the
  retained proposals, `leading` only among co-leaders. Site-level properties
  refer to the earliest surviving witness for a winning proposal. Here `both` is
  the intersection of `different_words` and `separated`. Each triplet reports
  hits, gains of Tie over the displayed method and losses of Tie.
- [Post-return reports](test-after.txt) keep earlier words fixed. The `raw`
  comparisons use the renewed B and C alone. `again` is the previous renewed
  vote, retained wherever an extended comparison was unavailable.

## Inspect an individual choice

[Trace](trace.py) was added for diagnosis after scoring. It displays co-leading
witnesses, marked interval and displacement from J to J′. For large pools only
selected supporters are displayed. The optional edit changes one token strictly
inside J and repeats the choice on the same observations. It holds the
observations and switch fixed, so the substitution tests this particular choice
only. Page IDs refer to Wikipedia contributors in November 2023. Numbers in the
commands are split-local rows, visible counts and zero-based positions.

```sh
python3 -m ai.training.recurrence.interior.trace test prefix 2400 63 --change 11 avenue
python3 -m ai.training.recurrence.interior.trace test prefix 2225 27
python3 -m ai.training.recurrence.interior.trace test prefix 44581 36
python3 -m ai.training.recurrence.interior.trace test prefix 857 30
python3 -m ai.training.recurrence.interior.trace test observed 13327 14 --change 4 "men's"
python3 -m ai.training.recurrence.interior.trace test generated 13327 14
```
