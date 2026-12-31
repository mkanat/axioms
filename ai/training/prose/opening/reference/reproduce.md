# Reproducing the editorial and role checks

These checks share a corpus with [the opening transfer](../reproduce.md).
[The returns](placement.md) use its scored events and original article
revisions. [The alternate origins](roles.md) use the training position index and
draw their own questions. The latter require the shared literal and exposure
ledgers only at scoring time.

The role programs use Python 3.14 and GNU C++20. The last editorial audit
requires [the prepared raw files](../../../corpus/links/README.md) and its
version of DuckDB, solely to read the publisher's Parquet. Commands run from the
repository root. The corpus, full decisions and temporary files stay in
`tmp/symbols/prose/opening/reference/`.

```sh
python3 -m unittest ai.training.prose.opening.reference.test_events ai.training.prose.opening.reference.test_publication ai.training.prose.opening.reference.test_roles
d=tmp/symbols/prose/opening/reference
for s in dev test
do
    python3 -m ai.training.prose.opening.reference.questions "$s"
    python3 -m ai.training.prose.opening.reference.run estimate "$s"
    python3 -m ai.training.prose.opening.reference.run train "$s"
    python3 -m ai.training.prose.opening.reference.run write "$s"
    python3 -m ai.training.prose.opening.reference.audit "$s" >"$d/$s/check"
    python3 -m ai.training.prose.opening.reference.assess "$s"
    python3 -m ai.training.prose.opening.reference.events "$s"
    uv run --offline --no-project --with duckdb==1.4.4 python -m ai.training.prose.opening.reference.displays "$s"
done
```

## Return events

[The event reader](events.py) checks that it counted exactly the successful
first-event proposals of the original placement report. It reads the retained
displays at both positions and scans the rest of each article for the same X.
`<split>.labels` gives counts by placement. An event can contribute to several
aspects. `first_success` takes the first successful event per article after
checking the answer. `multiple` requires at least two distinct verified link
spans in the other paragraphs. The same linked span enclosing two occurrences
can never stand as two independent destinations.

[The display replay](displays.py) uses page revision, original shard row and
paragraph path. It requires agreement with every retained label's span and
original list index as well as the entire tokenized text. `<split>.displays`
counts both literal uniqueness and actual repeated candidates, even if an
original display also occurred as a substring of a longer word. In
`source_candidate` and `copy_candidate`, `both` means one or more matching
candidates at the exact width **and** at least one longer candidate. In
`candidate_any` it means both endpoint positions have some candidate. No
discarded link is assigned to an occurrence.

## Three observed roles

[Questions](questions.py) writes `plain` and `linked` under a subfolder named
for the split, each containing just the three pairs of addresses. `labels` in
that subfolder is a separate answer key, containing which prior use matched the
destination, the three display widths and whether the enclosing folded display
at C matched either earlier one.

[The training pass](occupants.cpp) stores only requested matrix columns,
including their mirrors. The estimate assumes every training occurrence of U
would give a different Z. Additional prompts can extend the table and leave all
existing cells unchanged. For each requested U we visit all of its positions,
taking complete paragraphs into account and deduplicating support by article.
Files contain little-endian unsigned integers.

- `columns` contains one record per requested position h of U relative to Z. A
  64-bit offset counts spelling IDs in `alternatives`. Four 32-bit values
  follow. These give `16 * U + 6 + h`, the number with support in at least three
  articles, the total with any support and a reserved zero.
- `alternatives` lists 32-bit spelling IDs, those with three-article support
  first. Each qualifies by observed distance **−h from U**. The actual X is
  removed during the query, so it can still be an alternative for other Xs.

[The comparison](decide.cpp) takes six left positions only for `plain` and
`linked`. `both` takes both sides of the linked positions. These are separate
executions. In either left-only view [the accessor](contexts.hpp) has no
operation on the following position or the paragraph end. Each `<view>.answers`
record traces the direct agreements and four choices. A negative choice favors
A, zero is a tie, a positive choice favors B. For each rule, `n_a`, `n_b`, `n_c`
give the greatest number of supported positions, `a`, `b`, `c` give numbers of
retained alternative spellings, `ac` and `bc` give intersection sizes and `z_ac`
and `z_bc` give an example from each intersection or zero for none. These
examples have no influence on the choice.

[The audit](audit.py) re-enumerates distinct articles from individual spelled
positions in a deterministic spread of 96 requested columns. For 64 questions in
each view it reconstructs every choice using Python sets and exact fractions.
[The small tests](test_roles.py) include changing the hidden text and rebuilding
**all** requested columns, including those in the two-sided view. The entire
left-only outputs must stay identical.

## Reading the result files

[The scorer](assess.py) reconstructs choices and uses the
[paired counts](counts.py) for comparisons. The row names apply in all files.

- `near` compares the immediately adjacent visible Mass or Masses. `run` counts
  matching contiguous visible positions out from X, adding both sides when
  available. `same` counts matches at all corresponding visible offsets. `cues`
  compares shared eligible spellings as a fraction of their union.
- `signed` compares sets of alternative spellings. `reversed` negates every
  signed offset. `far` omits −1 and +1. `once` requires a single occurrence.
  `common` compares just the sizes of the signed intersections.
- `run_` followed by a method uses that method only on ties after `run`. `a` and
  `b` simply choose that use every time.
- `different_neighbors` requires all immediate visible positions to exist and C
  to share none with either earlier use at that same position. `no_shared_cue`
  includes missing cues. `disjoint_cues` additionally requires a cue in each
  use. `no_signed_and_disjoint` adds that there are no literal matches at
  **any** corresponding offsets between C and the others. `multiple` requires
  every best alternative set to have at least two supporting constraints.
  `intersection` requires at least one shared alternative. `broken_tie` requires
  tied contiguous agreement and a definite choice from the alternative sets.
- In `<view>.editorial`, `aa`, `ab`, `at` are the choices A, B, tie when A had
  the correct destination. `ba`, `bb`, `bt` repeat this for B. Divide
  `points_x2` by `2 × n` to score indecision at half credit. `tie_a_hits` gives
  correct choices if ties instead choose A. `up` and `down` count pages gaining
  or losing net half points against `run`.
- In `<view>.writing`, `first` includes End and uses all `n` questions. `six`
  requires six real positions and uses `n6`. `through` includes an earlier End
  and uses `n`. Other fields paired against `run` count changed replies, gains,
  losses and articles with net gains or losses for the corresponding horizon.
  `editor` uses the earlier answer that corresponds to the hidden target and is
  an explanatory comparison only.

## The publication step

The initial display replay stopped on development paragraph 11,475. The
[parser](../../../corpus/links/parse.py) had accepted a `Help:IPA/English`
label. The [publication step](../../../corpus/links/merge.py) then dropped it
because a title containing a colon must identify a unique article to qualify. We
had compared the parser output directly to the published spans. Before
continuing the audit we applied the same directory check to the replayed spans
**after** overlap resolution and to the potentially ambiguous displays. This
uses only the title lookup of the existing corpus. No inference or writing
decision uses it. No placement or role score changed.

The [initial manifest](design.sha256) records the first version of the replay as
well as every role and label program. A [second manifest](publication.sha256)
covers the corrected replay, [its change](publication.diff) and
[three new tests](test_publication.py). Check both from the repository root
without changing any source file.

```sh
ref=ai/training/prose/opening/reference
grep -v '/displays.py$' "$ref/design.sha256" | sha256sum -c -
sha256sum -c "$ref/publication.sha256"
original=$(awk '/\/displays.py$/ {print $1}' "$ref/design.sha256")
patch --reverse --silent -o - "$ref/displays.py" "$ref/publication.diff" |
    sha256sum | grep "$original"
```
