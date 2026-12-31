# Replaying the width checks

Run these commands from the repository root with Python 3.12 or newer and the
[Simple corpus](../../../corpus/simple/plan.md) in place. The programs stream
the paired text files. No titles or external vocabulary are required.
[The plan](plan.md) preceded the paired-data analysis. The
[alternatives](competition.md), [repeated positions](returns.md) and
[supported widths](support.md) followed successive development observations. The
[manifest](before.sha256) records the study plans, code, tests and earlier
digests before any paired reserve or test analysis.

```bash
checks=ai/training/simple/write/checks
suite=ai.training.simple.write.checks
sha256sum -c "$checks"/*.sha256
python3 -m unittest discover -s "$checks"
python3 -m "$suite.replay" train
python3 -m "$suite.competition" train
python3 -m "$suite.support" train
```

The original result should contain 30 entries after screening 10,270 pairs of
edges. The alternatives begin with a larger set, including individual right
edges. They must reproduce the full original evidence for `all2`. The last pass
recovers the 2,782 positive examples for 152 keys from `rival2`. Keep the local
tables, text and per-question records under `tmp/symbols/simple/write/checks/`.
Each ledger gets a SHA-256 digest before scoring.

Run the following for each **released** split. Supply `--different` to all five
commands for the additional cohort. The training step is unchanged. The
independent proposals come first. The last command also requires the
[writer's](../design.md) original width ledger
`tmp/symbols/simple/write/dev.land.tsv`, or its counterpart for the chosen
split. Files for the second cohort have the prefix `different-`.

```bash
split=dev
python3 -m "$suite.replay" "$split"
python3 -m "$suite.competition" "$split"
python3 -m "$suite.effects" "$split"
python3 -m "$suite.returns" "$split"
python3 -m "$suite.report" "$split"
```

The last diagnostic uses the outputs of `returns`. It takes the cohort name with
its prefix, if any. Multiple released cohorts can share one scan for exact
author continuations in training.

```bash
python3 -m "$suite.support" dev different-dev calibrate different-calibrate
```

`report` checks every independent proposal against the writer's, in order,
before producing totals. `effects` checks the original majority condition
against the sealed, independent replay before measuring any of the alternatives.
Every turn uses the supplied prefix and the full ordinary text. A reply in this
check consists solely of resuming at a position and reading a span. No later
decision realigns on the author's answer within that span.

The [primary reports](results/calibrate/groups.tsv) correspond to the local
subdirectories named after each cohort. The
[additional reports](results/competition/calibrate/summary.tsv) come from those
same subdirectories inside `competition/`. Only summaries and verification
records are copied here. The linked examples are from calibration.

## Fields

All result tables are tab-separated UTF-8 with a header. Each count is literal.
Positive and negative page effects are based on the net number of answers gained
on that page. Overlapping questions can reinforce or cancel one another. The
first member of a subset is always chosen before testing whether enough of the
author's text remains.

- `articles.tsv` counts input lines. `coverage.tsv` partitions author
  continuations for all openings and for aligned or selected subsets. The absent
  tests use the supplied ordinary paragraph. `two_unsupplied` also requires
  absence from the current Simple opening. `apart` requires both spellings
  present separately and no occurrence together in the right order.
- `groups.tsv` and `keys.tsv` report matched outcomes for the original proposal.
  The key identifier is its rank starting at zero in Unicode order of the two
  case-folded spellings among the qualified training pairs. The row `first_key`
  keeps one issue ever per key in this split. `without_largest` removes the pair
  with the most supporting training pages, breaking ties lexically. Other group
  names are defined in [the scoring code](report.py). The groups overlap.
- `training.tsv` summarizes the alternatives. Each admitted pair of edges
  contributes its first eligible count on a page. One page may contribute for
  many pairs. `right` omits the left spelling. It uses the two-position `rival`
  test for every control comparison. The `left` control tries only the most
  strongly supported right edge for this left spelling, resolving final ties
  lexically before looking in the source.
- `summary.tsv` counts the effects of changing the admission rule. `literal`
  copies the pair at `u` on any aligned opening and abstains without alignment.
  `with_move` makes exactly the proposed substitutions in this answer set.
  Divide the difference by `all_two` for the change over all openings with two
  real words remaining. `aligned_two` restricts this denominator to aligned
  openings. The matched `move`, `copy`, `fixed` and `fallback` counts refer
  exclusively to the proposed transfers. If the usual width travels past End,
  `fixed` abstains and `fallback` uses the literal position. Landing exactly at
  End predicts End in both cases. `rival2_groups.tsv` and `rival2_coverage.tsv`
  repeat the original breakdown for this follow-up.
- In the matched tables, `n` counts all attempts including any with no text
  left. `available_two` requires two real tokens remaining, punctuation
  included. `next` includes the immediate End question. `through` checks either
  two real tokens or a common earlier End. `six` ignores tokens containing no
  letter or number and requires six remaining. `up` and `down` compare the
  chosen position to the fixed width on two real tokens. `copy_up` and
  `copy_down` compare to the literal source.
- `controls.tsv` compares the two-position tests with other places to resume.
  `move` is the chosen landing and `other` is the named intervention. `changed`
  selects the cases where these two positions differ. Blank strata are omitted.
  `won`, `lost`, `both` and `neither` partition `available_two`. Here `up` and
  `down` compare with the named place.
- `returns.tsv` gives effects of repeating a decision at the same edges or
  positions. See [the definitions](returns.md). In particular, `first_key` in
  this table refers to the first selection of that key **on this page**.
  `first_eligible` also checks for earlier opportunities which lost to a
  different pair of edges.
- `support.tsv` uses only first eligible exposures. `known` means that a
  positive training article had exactly this width. `known_nonmodal` further
  requires a difference from the usual width. The omitted sequence includes both
  boundary tokens. `new_gap` and `new_landing` compare with the same key's prior
  positives. `two_absent` and `six_absent` here refer to the author's
  continuation being absent from both training introduction collections. See
  [the support plan](support.md) for the other breakdowns. `key_fixed_min` and
  `key_fixed_max` give the least and greatest net gain over the usual width
  after removing each single key in turn. A `right` prefix groups by right-edge
  spelling. A `copy` comparison uses the literal continuation. Key and spelling
  counts include ties and short answers.
- `verified.txt` and files ending in `_verified.txt` record the input digests
  for the corresponding check. Recomputing the digests can detect changes to
  these local records. It does not prove that every experimental choice was made
  in advance.
