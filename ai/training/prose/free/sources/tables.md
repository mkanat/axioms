# How to reproduce and read the source checks

## Run after decisions are sealed

Use the repository root. Prepare the [prose files](../../files.md) and
[literal catalog](../../literal/), then obtain all three
[issued panels](../run.py). The last command below also needs the corresponding
[independent audit](../../combined/checks/plan.md) and
[chain](../../combined/chains/plan.md) event tables. No program here makes a
generation decision.

```sh
python3 -m unittest ai.training.prose.free.sources.test_sources
python3 -m ai.training.prose.free.sources.run dev --pilot
python3 -m ai.training.prose.free.sources.audit dev --pilot
python3 -m ai.training.prose.free.sources.restart dev --pilot
```

For full runs remove `--pilot` and specify the partition. The optional
`--publish` on `run` and `restart` writes the compact tables and checksums
alongside this document. The larger files stay in
`tmp/symbols/prose/free/sources/{pilot,dev,test}/`. To see an individual
full-size run, use
`python3 -m ai.training.prose.free.sources.show SPLIT GROUP NUMBER`, adding
`--method NAME` to select a writer other than combined6. The number is the
zero-based request in the original partition. The displayed alternatives
labelled **Possible** are one shortest decomposition. The actual decisions can
have different sources.

If [the free outcomes](../score.py) have also been counted, add `--outcomes` to
the audit command. It compares request, word, End and six-position counts,
including the independent count of sixes visible in the original article. It
also reconciles first departures with final membership and checks the partition
totals.

[records.py](records.py) checks the panel hashes, real positions taken from each
proposal, all recorded One widths, the author's widths, the independent
six-position exposure records and the One invariants. [align.cpp](align.cpp)
uses the exact common-ending catalog and inspects all remaining training
positions. It searches the article separately. A complete match cannot cross the
zero at a paragraph boundary. The run never adds the draft to those sources.
[audit.py](audit.py) looks up every saved positive witness directly and checks
whether it really lies in the permitted span. On the pilot it also reconstructs
T from the original integer paragraphs and checks each maximal width, each
terminal width and the next longer width for absence. E and P get separate
direct text searches. The [unit tests](test_sources.py) include every substring
of a small fixture and independent enumeration of possible source orders.

## Files on individual openings

The local `flags.tsv` is keyed by `group`, `n` and `method`. The fields `train`,
`earlier` and `prefix` are independent indicators of the entire nonempty real
answer appearing continuously in T, E or P respectively. A 6 suffix on a field
name applies the same question to the first six. An empty field denotes too few
positions. The `length` column always excludes End.

The local `bodies` file has the paragraph ordinal, the visible count and the
number of distinct real drafts for each opening, followed by one line per
distinct body with its length and spelling IDs. The binary `records` has one row
for the opening and then one per real position for each distinct body. Each row
is nine little-endian unsigned four-byte integers. T, E and P each have a
maximum ending width, an absolute position at the end of one witness and a
maximum ending width immediately before End. P has no known End. A zero width
has site zero. The T query includes the prompt and the draft to date. The E and
P queries use only the draft to date and have width zero at the opening. A wider
T witness also proves membership of every shorter suffix.

## Count tables

All entries are counts. Only observed groups get rows. The three panels have
different sampling conditions. The `author` is the actual continuation capped in
exactly the same way. Position counts include punctuation. A “body” is the
nonempty sequence of real positions before End, abstention or the cap. T, E and
P retain the definitions in [the plan](plan.md), and A means E or P. Membership
in A requires one continuous occurrence in **one** of those two sources.

### Presence, length and stopping

- **passages.tsv** counts all requests, then each of the three stops, then
  actual first 6, 12 and 24. The `limit` row gives 36. The difference
  `n − bodies` counts empty replies. Of the bodies, `supported` had positive
  W(0). Those split into `retained` at full width, `shortened` still attached to
  at least one position, `detached` attested in T with no attachment, and `lost`
  absent from T. The other counts include bodies with W(0) zero. `both` means T
  and A. `outside` means none of T, E and P. An `unavailable` body has at least
  one spelling absent even individually from all three. `pieces` sums the
  minimum partition lengths for the remaining bodies. The final counts break out
  those needing at least two pieces.
- **ends.tsv** restricts to explicit End. `supported`, `retained` and
  `retained_end` include immediate End. The last requires the entire initial
  alignment through End. The remaining fields count only nonempty bodies, with
  `train_end`, `earlier_end` and `either_end` requiring the boundary.
- **windows.tsv** requires six real positions. The `outside` rows select whole
  bodies absent from T, E and P. Among all sliding sixes, `seen` counts
  membership in at least one source, `echo_only` counts those absent from these
  sources but completed earlier along the draft, and `fresh` counts the rest.
  These three sum to `windows`. `covered` counts real positions in any seen six,
  once each. The last columns count drafts satisfying the indicated criteria. A
  [period](restart.md) can leave the body outside all three while introducing no
  fresh six.

### Paired counts

Each comparison requires the same length on both sides. For a condition such as
T membership, `train_both` counts joint occurrences, `train_left` the left side
alone and `train_right` the right side alone. Subtract their sum from the common
denominator to obtain neither. The denominators are conditional on continuing to
write and can change across comparisons.

- **pairs.tsv** names the left and right methods. `paired` is the number
  reaching the stated length on both sides and `same` counts equal text there.
  For retaining the original W, the denominator is `supported` among those
  pairs. The `12_clear` row excludes paragraphs wholly or for 32 positions in
  training. This is an evaluation screen.
- **after.tsv** uses the writer on the left and the author on the right. `n`
  requires a real mismatch. The comparison begins immediately **after** that
  first unequal Mass and uses the following 6 or 12 positions. A difference only
  at End is ineligible.
- **routes.tsv** uses [restricted source orders](routes.md). `n` counts nonempty
  bodies. Exclude `unavailable` from all necessity denominators. `min_t` and
  `min_a` count cases where a shortest partition can stay within T or A
  respectively. `min_mix` and `min_return` require both sources and at least two
  changes respectively among all shortest partitions. `forced_mix` and
  `forced_return` repeat this with unlimited pieces. Among those requiring one
  change at the minimum, `one_left` means only TA works with one change,
  `one_right` only AT, `one_both` either. The corresponding two-change columns
  compare TAT and ATA when at least two changes are required. `min_three_plus`
  counts cases where neither suffices.
- **route_pairs.tsv** compares combined6 on the left with history6 on the right.
  Both must write at least twelve positions. Apply the necessity checks to
  exactly those twelve.

### Actual decisions and exchanges

- **departures.tsv** gives the decision where the first loss of each kind
  occurs. `lost_width` and `lost_at_end` split first losses of a positive
  initial match into real positions and a final End alone. `left_train` and
  `left_all` concern the real body on its own. `slot1` through `slot6` index the
  committed position within this decision. Error fields refer to the first
  unequal real Mass. `next_six` requires six more real positions and the last
  three fields describe those positions.
- **origins.tsv** takes nonempty drafts with a training origin on the first
  decision (`with_site`). `first_exact` checks the whole body against the
  training text after that site. `ended` counts explicit End and `exact_end`
  requires literal agreement through it. For drafts with a second decision
  (`reopened`), `left` counts any departure from the advancing initial
  coordinate. A different recorded site and an unrecorded site can both occur.
  `back` counts an exact return after a departure. `left_exact` and
  `left_retained` check the real body at the first site and at any initial
  maximum-width witness despite such a departure. Only `later_steps` and
  `at_first_site` count decisions. There is no width adjustment in this table.
- **moves.tsv** requires combined6 to start with a confirmed move. The scopes
  split by equal vs unequal widths and an exact first real six vs all other
  cases. A `clipped` X extends past position six. Among drafts completing X,
  compare the next real positions after both X and the initial six with the
  width-adjusted donor. `paired` requires those positions on both sides.
  `outside` checks the entire resulting prefix. `named` requires a decision
  starting inside the tail interval at the adjusted donor site. The suffix `hit`
  or `_donor` adds exact donor agreement. `miss_then_six` requires a real
  mismatch in the entire remaining overlap followed by at least six comparable
  positions. `back_six` finds any subsequent run of six at the adjusted offsets
  there. `all_three` also requires the author to reach the stated interval. Its
  comparisons concern only that interval.
- **shifts.tsv** follows [the unequal-width check](shift.md) with adjusted
  position on the left and unchanged position on the right. The author must
  independently complete X in the author rows. `paired` requires both donor
  intervals and the observed text.
- **restart.tsv** is the separate [all-opening comparison](restart.md). The
  stated length starts after the six shared real positions. `attached`, `sixes`
  and `singles` are nested bounds, from most to least restrictive. `one` and
  `combined` are exact whole-writer restarts. `both` counts their intersection.
  The other fields count combined hits satisfying each bound.
