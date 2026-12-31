# Repeating the comparison

Use the [shared preparation](../files.md). Generate the [literal](../literal/)
One and Three ledgers and common training catalog, [overlap](../overlap/) rows
and six-position exposure, and [combined](../combined/) prior and final `next`
and `six` ledgers. Generate [combined survival](../combined/chains/) too for the
optional cross-check. Run from the repository root.

```sh
sha256sum -c ai/training/prose/paths/before.sha256
python3 -m unittest ai.training.prose.paths.test_paths
python3 -m ai.training.prose.paths.finite
python3 -m ai.training.prose.paths.matrix.verify
python3 -m ai.training.prose.paths.matrix.closure
python3 -m ai.training.prose.paths.run pilot --chains
python3 -m ai.training.prose.paths.run dev --chains
python3 -m ai.training.prose.paths.run test --chains
```

A [separate finite supplement](matrix/worlds.md) checks how much can be
recovered from the displacement sets alone, with no corpus files. Recreate its
table as follows.

```sh
sha256sum -c ai/training/prose/paths/matrix/worlds.sha256
python3 -m ai.training.prose.paths.matrix.worlds | diff - ai/training/prose/paths/matrix/worlds.tsv
```

Outputs of the prose trial stay in `tmp/symbols/prose/paths/{pilot,dev,test}`.
Omit `--chains` to skip the independent survival counts. For a staged run, use
the same partition with `--part bounds`, `--part routes`, `--part issue`,
`--part score`, `--part nested`, `--part matrix` and `--part check` in turn. The
first two need only previously issued ledgers and corpus positions. Issuance
takes the training catalog and visible openings. Its results never depend on the
bounds. Each additional writing trial takes place before its own scoring. The
matrix writer reads only the visible paragraph prefix and training index. A
separate pass uses the author's words to measure admissible substitutions.

## Files

The tables have one header row and tab-separated fields. A Boolean clear field
of zero includes all paragraphs. One excludes complete overlap and a shared run
of 32 or more real positions. Overlapping cuts may measure the same passage many
times. Keep horizons separate.

### `bounds.tsv`

Threshold `k`, screen and real length `h`. The five columns from `silent` to
`absent` partition `n`. The [width test](argument.md) defines the categories.
`direct` allows one witness after the original width. `single` and `block`
reopen this rule at one and six real positions. Additions and drops compare with
direct. `possible1` and `possible6` allow any positive retained ending at the
given stride, requiring joint threshold support. Events and loss sum minimum
release counts and amounts on possible openings. The last frequency bin `more`
includes four or more events.

### `routes.tsv`

All six-real openings and successful subsets by writer and stride. A gain of one
means a success missed by One using the same vote and stride. For `3-1` use
Three's initial width, then test for one site. `1-1` and `3-3` apply the same
minimum throughout. `remove` subdivides `shorter` by how many preceding
positions to give up in one change. `lost` gives the first failed retention,
zero for silence at the opening and seven for still supported at six. `changes`
and `amount` give minimum changes and positions released with positive endings
at each position.

### `end.tsv`

Each row starts at `min_real` and stops before the next group. The last group
includes all longer remainders. `one_real` requires a positive starting width
and availability of the whole real remainder. `one_end` and `three_end` require
joint support through End. `ordinary` uses Three's visible test and a single
site for the extension. `change` allows positive shorter endings. The named
columns give actual complete recoveries.

### `sample.tsv`

Paired results of the [writing trial](plan.md). `joint` requires three articles
for the reply, `same_width` takes the ordinary vote at the same released width,
`sites` requires three sites starting at Three's width. `hold`, `release_one`
and `fallback` retain ordinary Three outside the named allowance. `release3`
includes larger releases. `through` allows an earlier End, `six` requires six
real positions, `next` includes immediate End. Suffix `_1` means repeated next
votes. Pages ahead and behind compare totals within each article.

### `generated.tsv`

Reissued continuations reaching six real positions. The initial alignment is
Three's. `last_site` and `three_pages` give first loss of one and three
articles, with seven for no loss. `loss` is the final deficit in three-article
width. `new` means absent from training even by itself.

### `cycles.tsv`

[State joins](follow.md) with `extra` additional distinct votes. Read the `all`
period rows for totals. The remaining cycle rows subdivide them. `largest`
counts starts reaching the most frequent cycle. `first` identifies a
reproducible opening by request number.

### `long.tsv`

Exact sampled prefixes after state joins. Unknown means the joined path ran out
before the first mismatch and the requested length. Wins and losses compare the
joint writer with ordinary Three, counting only fully determined pairs.

### Nested sample

[The smaller study](nested.md) publishes `nested.tsv` at each length. Here
`real` counts generations reaching that many real positions. `pages` counts
those retaining three original articles and `retained` counts those retaining at
least one. `exact_new` counts exact author matches absent from training.
`nested-long.tsv` follows the `long.tsv` format. `fates.tsv` pairs outcomes for
ordinary Three and the joint arm, giving the period after any cycle label.

### Matrix comparison

See the [direct matrix experiment](matrix/). In `matrix.tsv`, start `one` or
`three` specifies the original width. `literal` requires a single witness after
that width. `fixed` and `maximal` refer to the independent matrix checks. Gains
and losses compare maximal with literal. `new` counts continuations absent as
one piece from training on positive starts. In `admission.tsv`, the first
permitted suffix must be positive. `offered` and `admitted` count distinct other
replies per opening, whereas `no_other` and `accept_other` count openings.
`nested` gives the denominator for substitutions. In `forced.tsv`, `unique`
means the writer answered. Its `wider` subgroup retains more positions than the
longest literal alignment. `new_hit` counts answers unavailable at that literal
alignment. The comparison is One Column. Equal silence counts as agreement,
never a hit.

The [enlargement experiment](matrix/closure.md) partitions `fixed` in
`closure.tsv` into `literal` with a witness already, `add_same` needing an
additional witness at the same width, `add_wider` needing a greater width and
`blocked` where no addition suffices. All proposed additions must preserve the
matrix. The separate `extra` count needs an addition and would fail with every
compatible row added.

The local binary files are disposable. `ends` stores both terminal widths per
paragraph. `claims` stores each sampled decision, two ballots and their stepwise
traces as [90 unsigned integers](issue.cpp). `extra` stores the method, step,
old width, Mass, retained width, new width and old ending, one record per
additional decision. The `nested` file holds the opening number and two traces
of the next 58 decisions with four integers per step. The matrix trial stores
five integers per opening in `forced` and 25 in `matrix`. The
[reader](matrix/measure.py) gives the exact layouts.

## Checks

The [finite enumeration](finite.py) uses all 560 multisets of three rows of one
to three binary Masses. Use each row as a separate article at thresholds one,
two and three. Also group the first two rows in one article at threshold two.
Use all nonempty binary openings and replies up to length three, adding three
openings and one reply containing an unknown Mass. This gives 571,200 cases.
Direct membership, site projection, terminal survival and repeated maximal-width
decisions agree. Exactly 17,059 cases keep joint support throughout. Exhausting
all choices of positive retained width also verifies the cost formulas at three
strides, with 138,688 feasible case and stride pairs. The
[small fixtures](test_paths.py) include longer block boundaries.

The [replay](verify.py) checks every pilot terminal width against direct
training row comparisons. It recounts 98 pilot openings from raw positions,
including site versus page disagreements, with both arms and repeated votes. It
also checks every 991st additional decision in each arm. In every partition the
new writer must recover the stored One and Three widths and ordinary answers on
its sampled openings. The six-position bounds and cost totals must agree under
two different implementations. The [chain check](../combined/chains/) compares
all ordinary One and combined six-real and complete recoveries. The independent
exposure search must agree at every real six.

The matrix [pilot audit](matrix/verify.py) reads physical rows to calculate
offsets independently in both directions. Its complete column intersections
check the forced writer and the eight-alternative cutoff. In each partition a
second check compares generated sixes and their initial and final alignments
between the matrix and literal reports. The answers forced by the matrix must
equal the exact count of unique author placements. Each proved cycle in the
smaller sample must continue writing all 64 real positions.
