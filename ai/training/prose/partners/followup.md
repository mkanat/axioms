# Repeating the later comparisons

Follow [the original run order](reproduce.md) to prepare the common positions,
observations and panels. The following steps were added during development. Use
`dev` throughout for development or substitute `test` throughout for the
separate test. Append `--pilot` to use the small development rehearsal for the
writing, scoring and observation checks. The summary verification uses the full
published counts.

## Write before inspecting the author

After `run write` with the default cap of 32, issue the other ballots.

```bash
python3 -m unittest ai.training.prose.partners.test_extensions
python3 -m ai.training.prose.partners.agreement dev
python3 -m ai.training.prose.partners.matched dev
python3 -m ai.training.prose.partners.rejoin dev
```

The [agreement writer](agreement.py) uses only the original votes and the
training +1 table. Its `.agreement` and `.unseen` files are compact changes to
`one_col`. The [origin exchange](matched.cpp) uses training postings to test the
absence of each proposed predecessor pair. The
[construction experiment](rejoin.cpp) reads up to seven positions after each
occurrence of a selected final word. It gets the preceding donor sites from
[the original ballots](rejoin.py). These new comparisons keep separate records
under the same working directory.

## Read a new opening directly

The [agreement reader](agreement_reader.py) needs only the training tables and
the observations created by `run observe`. Give it a sequence of positive
integer spelling IDs from a single paragraph, with fresh IDs for unknown
spellings starting at the size of the training vocabulary. Omit End.

```python
from ai.training.prose.partners.agreement_reader import Reader

reader = Reader()
change = reader.complete(prefix)
all_changes = reader.proposals(prefix)
```

`None` means keep the ordinary one-occurrence literal choice by column.
Otherwise the result gives up to six more positions padded by zero from End
onward. The dictionary has keys `agreement` and `unseen` only when the
corresponding variants would make a change. The [initial reader](reader.py)
remains available for the original three ballots.

## Verify and measure

Use all three observation caps from [the original run](reproduce.md) and the
common overlap results for scoring. Prepare the earlier ten-article checks
before [displaying examples](examples.md).

```bash
python3 -m ai.training.prose.partners.agreement_reader dev
python3 -m ai.training.prose.partners.matched_check dev
python3 -m ai.training.prose.partners.rejoin_check dev
python3 -m ai.training.prose.partners.growth dev
python3 -m ai.training.prose.partners.agreement_score dev
python3 -m ai.training.prose.partners.agreement_score dev --cap 8
python3 -m ai.training.prose.partners.agreement_score dev --cap 16
python3 -m ai.training.prose.partners.matched_score dev
python3 -m ai.training.prose.partners.rejoin_score dev
python3 -m ai.training.prose.partners.verify dev --source tmp/symbols/prose/partners
```

The direct reader checks every 16,384th cut plus a systematic sample of changes
from each ledger. The [control audit](matched_check.py) reconstructs the
exchanged votes every 1,024th eligible opening. It scans every posting of each
audited spelling, independently of the binary search used when writing. The
[construction audit](rejoin_check.py) reconstructs every method on every 512th
starting ballot. Each check starts at the first applicable entry. All three use
every entry on the pilot. The last scorer makes one additional pass over
training with the [exact six-position search](../overlap/run.py).

[The table check](verify.py) compares published counts across ledgers, each tier
of the writing rule, observation caps, exchanged origins and constructed tails.
The following uses only the small counts included here.

```bash
python3 -m ai.training.prose.partners.verify dev
```

## Reading these tables

The files in `results` retain raw integer counts. See
[the earlier field guide](reproduce.md#reading-the-evidence) for common
denominators, novelty, article directions and the meaning of each length.

- `.growth.tsv` compares [nested observation samples](growth.py). `shared` keeps
  the cuts where both sizes yield a decision. For `added`, the smaller sample
  falls back to the literal answer.
- `.agreement.tsv` measures the [procedures](agreement.md), with their literal
  fallback on the entire eligible population. `changed` retains actual changes
  to the first position. `via_` divides them by the winning stage. `offered_new`
  means the proposal is absent after the last Mass in all training. `new_via_`
  counts these cases by stage. `new_different_any` also requires the ordinary
  plurality over all donors to disagree. `new_different_both` additionally
  requires the eligible pool to produce a different first proposal. `clear` uses
  the common paragraph overlap check. `.agreement-pairs.tsv` keeps the full
  matched comparisons. For treatments of stage two, `both`, `trial_only` and
  `control_only` count the openings where stage one had no majority with the
  required support and stage two succeeded in the indicated arms. A smaller
  numerical suffix uses the previously written decisions from 8 or 16
  observations per half.
- `.agreement-types.tsv` counts distinct `x f` offered and recovered at least
  once, and the numbers of successful articles and last spellings. `letters`
  counts recovered alphabetic occurrences and `alphabetic` counts the
  corresponding distinct pairs.
- `.matched-coverage.tsv` reports availability of the
  [exchanged observations](matched.md). Draw zero is the main comparison. In
  `.matched.tsv`, `actual-control` gives the control in `before` and the
  original observations in `after`. `actual-base` and `control-base` compare
  each arm to the identical fallback. For the raw ballots that fallback is the
  eligible pool with any indicated novelty restriction. For agreement it is the
  writer with stage two omitted. `equal` requires an equal positive number of
  voters. `new_` rules require a proposed alphabetic word absent after both the
  last Mass and the control spelling, even in the fallback.
- `.rejoin.tsv` reports the [construction procedures](construction.md).
  `new_first` restricts **proposals** to first words never seen after the last
  Mass. `issued6` counts complete six-position proposals even where fewer
  positions were actually left. `new6` counts those absent from all training.
  `recovered_new` requires exact agreement with the author. `.rejoin-pairs.tsv`
  counts wins and losses against each control. `active` measures the specific
  evidence described in the construction plan.
