# Reproducing the fresh writing trials

Read the [frozen plan](plan.md), the [two-option test](protocol/recognition.md)
and the [given-location test](protocol/locations.md) first. All commands run
from the repository root with Python 3.12 or later, a little-endian machine and
a recent C++20 compiler.

## Checks without the training corpus

The authored English and the replies of the agents who checked the labels are in
this directory. These commands check the files, reassemble the masked questions
and exercise the scorer and scanner on small fixtures. The full ledger releases
38,597 distinct requests including all repeat measurements. Only the current
text, earlier paragraphs and a track defining the budget are needed, along with
a digest to recognize the request. The [preparation manifest](before.sha256) was
frozen on 31 December 2026 at 12:32 UTC with SHA-256
3b0cde57d8e2f8f405b25422cc874b49109fdd7b73b442f930eaa89d869f3a2f.

```bash
sha256sum --check --quiet ai/training/prose/prompts/before.sha256
python3 -m unittest discover -s ai/training/prose/prompts
python3 -m ai.training.prose.prompts.labels --packets
python3 -m ai.training.prose.prompts.labels
python3 -m ai.training.prose.prompts.extra --packets
python3 -m ai.training.prose.prompts.extra
python3 -m ai.training.prose.prompts.prepare
```

## Open replies

Use the prepared [2026 position files](../files.md) and full
[interactive reader](../live/README.md), including the training tables of the
[combined writer](../combined/plan.md). Development elsewhere fixed the writing
rules. No test labels enter the writer. Keep the full writing ledger under
`tmp/symbols/prose/prompts/`. The first command takes only the visible question
table and the shared training preparation. Give the literal and history rules
exactly the same prefixes and paragraph boundaries.

```bash
python3 -m ai.training.prose.prompts.issue
python3 -m ai.training.prose.prompts.audit --replay
python3 -m ai.training.prose.prompts.issue --reverse
python3 -m ai.training.prose.prompts.audit --reverse
```

The second run is a check of order effects and can be omitted for ordinary
scoring. In `issued/answers.tsv` each line gives a visible question ID, method,
new words, stop reason, list of decision sources and list of training addresses.
A zero address means the proposal carries no direct training address. A nonzero
address identifies an origin. A transferred word can differ from the occupant of
that location in training. For an attributed view of a single trial, run
whichever of these is useful.

```bash
python3 -m ai.training.prose.prompts.display home-04 --sources --method combined
python3 -m ai.training.prose.prompts.display order-01 --track pairs --tag 0
python3 -m ai.training.prose.prompts.display arts-01 --track roles --tag new/reword/prior/012/0
```

Omit `--tag` to list available versions of the named family when there are
several. Track `control` uses the three alternative histories. The sweep tag is
the number of visible tokens. Under `roles` the fields in the tag give the type
of name, phrasing, location of evidence, assignment of people in record order
and requested statement, starting with zero. Under `labels` they give the type
of name, proximity to the account label, assignment, requested statement and
which of the two accounts is final, starting with zero. The choice tracks are
`pairs` and `more`.

## Reading and controls

```bash
python3 -m ai.training.prose.prompts.reading --packets
python3 -m ai.training.prose.prompts.reading
python3 -m ai.training.prose.prompts.natural
python3 -m ai.training.prose.prompts.controls
python3 -m ai.training.prose.prompts.exposure
```

`reading --packets` regenerates the exact materials assigned to the anonymous
readers. Their decisions are in `judgments/reading/`. The receipt binds both
packet indexes, the sealed open run and [the rubric](protocol/reading.md).
Scoring checks the exact wording and order of each packet before joining the
grades. A fresh run of the agents could give different judgments. Keep the
original decisions to reproduce the published counts.

## Additional information supplied after open writing

```bash
python3 -m ai.training.prose.prompts.masked
python3 -m ai.training.prose.prompts.locations
python3 -m ai.training.prose.prompts.observe
python3 -m ai.training.prose.prompts.rank
python3 -m ai.training.prose.prompts.assign
python3 -m ai.training.prose.prompts.recognition
python3 -m ai.training.prose.prompts.resolve
```

The first two commands release pairs of options and the three locations. The
third performs a shared sequential scan of the training words and verifies the
token frequencies. The fourth and fifth seal the anonymous preferences. Only the
last two commands compare these preferences with the original assignments. The
scanner can also be tested independently with
`python3 -m unittest ai.training.prose.prompts.test_observe`.

## Guide to the counts

The scripts write aggregate tables to `ai/training/prose/prompts/tables/`. All
values are counts. Tables keep exact zeros. A row representing a subgroup is
already included in the corresponding all-items row.

- `natural.tsv` has one row per method, condition and text group. `eligible6`
  requires at least six remaining words or punctuation marks. `real6` counts
  exact matches on those cases. `through6` also accepts exact shorter replies
  through the correct End. The other horizons follow the same convention.
  `changes.tsv` gives changes at each window, gains and losses relative to the
  named comparator, and the net count after omitting any one passage. For
  control histories the original is the candidate and the changed history is the
  comparator.
- `openings.tsv` and `overlap_rows.tsv` describe exposure of supplied text.
  `overlap.tsv` tests displayed continuations, including authors and displaced
  controls. Read `found`, `also_last` and `also_tail` against `full`, the number
  reaching the window. `novel_six` means at least one six absent from training.
  `unsupplied_six` requires such a six absent from the visible text too.
  `sweep_overlap.tsv` groups each author's original six by presence in training
  and prior text.
- `readings.tsv` counts credit by criterion and strict joint credit. Use
  `both_all` for strict success and `all_at_limit` for success under the further
  length requirement. `content_and_join` counts both marks at full credit from
  both readers. Compare it with `both_join`. `reading_pairs.tsv` compares on the
  same openings. `agreement.tsv` counts unique nonempty displays. `verdicts.tsv`
  gives the two masked grades by text and all methods that produced the same
  response. A dash marks a mechanical miss without displayed words.
- `roles.tsv` and `names.tsv` describe the name test and spelling inventory.
  `balance.tsv` separates each role, `opportunities.tsv` separates levels of cue
  overlap and `swaps.tsv` compares two assignments differing by a single swap.
  In `versions.tsv` a pair differs only by the version labels. Read `both_good`
  against `n`, the number of pairs, and `correct` against `questions`. The same
  conventions apply to `open_choices.tsv` with `target` and `opened`.
- `recognition.tsv` contains assignment outcomes and, for `single`, direct
  opening outcomes. Use `twice / (2 × n)` for assignments and
  `twice_prompt / (2 × prompts)` for direct calls with half credit for ties.
  `recognition_changes.tsv` compares the matched calls. `improve` is the change
  in doubled assignment points. `choices_gain` counts changes in raw direct hits
  only where `choices_compared` is positive. `recognition_authors.tsv` groups by
  separate author and `recognition_items.tsv` lists signs for key decisions on
  individual pairs. Positive means correct apart from the `assignment` column,
  which gives the author's sign in the masked order.
- `locations.tsv` describes outcomes when given three locations. Use `hits`
  against `n` for unique correct answers. `perfect` and `families` refer to
  complete triples on all-item rows only. `sixths / (6 × n)` includes divided
  credit for unresolved calls. The related tables are `location_changes.tsv` and
  `location_items.tsv`. The latter gives the number correct out of three in each
  record for each kind of access.

## Checks on the recorded experiment

The original run produced 315,837 method replies. Reversing the questions and
methods gave the same answers, stops and addresses throughout. The public
interactive writer or an independent enumeration of the two copying controls
checked 87,012 replies. The [snapshot](reader.sha256) records the shared reader
source files as used at the start of the run. The repo can continue to change
these files. Use the [output digests](local.sha256) for the actual reply and
observation ledgers, retained locally to avoid distributing training excerpts.

The reading wave paused after 53 complete packets. Fresh agents took the
remaining 27 under the same instructions and packet checks. All 80 were
verified. No judgment was replaced based on its scores.

After scoring, a separate trace of the final choice on correctly closed echoes
helped explain the difference between the two column rules. This trace uses the
same sealed open ledger and adds no decisions.

```bash
python3 -m ai.training.prose.prompts.closure
sha256sum --check --quiet ai/training/prose/prompts/local.sha256
sha256sum --check --quiet ai/training/prose/prompts/results.sha256
```

The last check also works without local ledgers on a checkout with the original
tables, trace script and judgments. If omitting the optional reverse run,
exclude its entries from the local check.
