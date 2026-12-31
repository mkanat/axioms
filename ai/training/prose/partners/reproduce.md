# Reproducing the transfer experiment

Read the [study plan](plan.md) for the hypotheses, sampling and controls. All
positions use the [common format](../files.md). No linked targets, titles or
labelled associations are inputs.

## Run order

Use Python 3.12 or later with the standard library, a little-endian machine and
a C++20 compiler available as `g++`. Run from the repository root. For the small
rehearsal, prepare the [pilot](../pilot.py) and the pilot literal and overlap
tables. Append `--pilot` to each partner command below. All working files then
go below `tmp/symbols/prose/pilot/prose/partners`. Without that option they go
below `tmp/symbols/prose/partners`.

The [training scan](observe.cpp) needs the training text, offsets, counts, dense
page ordinals and alphabetic flags. Run it once for the shared training
partition. The [collector](collect.cpp) then needs the opening text, both
literal decisions per cut and the `three.witnesses` table. Use the same split
name throughout each run.

```bash
python3 -m unittest ai.training.prose.partners.test_partners
python3 -m ai.training.prose.partners.run observe
python3 -m ai.training.prose.partners.run collect dev
python3 -m ai.training.prose.partners.run write dev
python3 -m ai.training.prose.partners.ledger dev
python3 -m ai.training.prose.partners.ties dev
python3 -m ai.training.prose.partners.exchange dev
```

The [ballot](write.cpp) and both additional experiments read previously
collected training rows. They need no held-out text. The
[compact ledgers](ledger.py) use the common seven-integer records. Compare with
`one_col`, the longest literal ending observed at least once, voting
successively by column.

| Suffix of the split name | Decision                                                                  |
| ------------------------ | ------------------------------------------------------------------------- |
| `.slot`                  | Pairs of occurrences of `x f` and `P y f` counted without alignment       |
| `.replies`               | The same pairs, requiring repeated `x`–`y` alignment                      |
| `.novel`                 | Both alignments with `x f` unseen throughout training                     |
| `.exchange`              | Replace the first word of `.novel` with an aligned `z` observed after `x` |

The first three keep the literal continuation if they would leave the first Mass
unchanged. The exchange records every supported swap. Outside the eligible
population all four retain the literal answer.

After writing, use the common overlap tables and the following commands.

```bash
python3 -m ai.training.prose.partners.evaluate dev
python3 -m ai.training.prose.partners.issued dev
python3 -m ai.training.prose.partners.independent dev
python3 -m ai.training.prose.partners.reuse dev
python3 -m ai.training.prose.partners.tie_scores dev
python3 -m ai.training.prose.partners.exchange_score dev
python3 -m ai.training.prose.partners.audit dev
python3 -m ai.training.prose.partners.audit dev --reader
```

[Scoring swaps](exchange_score.py) makes one additional pass over training with
the [independent six-position scanner](../overlap/scan.cpp). The
[audit](audit.py) needs training postings. It compares the stored contexts
against actual paragraphs, checks the complete +1 column of each sampled `x`,
reconstructs 20 key criteria as sets of signed frames and recounts every ballot
on those cuts. By default it checks every 4,096th eligible opening. With
`--reader` it compares independent direct lookup to the first three ledgers at
every 32,768th cut, including ineligible cuts, plus 16 positions spread across
each changed ledger where available. Both defaults start with the first cut in
their population and check every cut on the pilot. Use `--stride` to choose a
different interval.

Repeat the ballot and its measurements using the smaller observation sets. A
separate deterministic ordering selects the 8 or 16 lowest priorities per
reservoir, keeping their original order for the rotation control. This avoids
favoring the earliest articles assigned to the original reservoir slots.
Selection happens before the predecessor exclusion. All paired controls still
see the same observations within each run.

```bash
python3 -m ai.training.prose.partners.run write dev --cap 8
python3 -m ai.training.prose.partners.evaluate dev --cap 8
python3 -m ai.training.prose.partners.run write dev --cap 16
python3 -m ai.training.prose.partners.evaluate dev --cap 16
```

## An isolated prefix

The [direct reader](reader.py) needs training postings and the observations from
`run observe`, independent of any evaluation split. Give it the training integer
IDs, starting unknown spellings at the size of the training vocabulary. Leave
out the End marker.

```python
from ai.training.prose.partners.reader import Reader

reader = Reader()
answer = reader.complete(prefix)
variants = reader.proposals(prefix)
```

The result of `complete` is a six-integer tuple padded with zeros after End.
`None` means keep the literal writer's answer. The dictionary contains just the
changes keyed by `replies`, `slot` and `novel`. The reader uses exact postings
and redoes the frame comparisons directly. It cannot look up a development or
test cut by number.

## Reading the evidence

- `.coverage.tsv` counts all requests, qualifying rare final Masses and two
  levels of literal support. `width_one` includes one-word openings.
  `unseen_pair` requires a preceding Mass. `prior_one` and `prior_two` count the
  earlier three-article matches of length at least three before the cap.
  `eligible_one` and `eligible_two` apply the 256-site limit.
- `.ballots.tsv` gives counts on each rule's own support. Compare methods on
  matched openings using `.pairs.tsv`. Ending 1 is the main population. `whole`
  chooses the most frequent whole continuation through six positions or the
  first End. `column` votes successively from the surviving rows. Both break
  ties by earliest contributing training occurrence.
- `first` counts correct first positions including End. `letters` and
  `letter_hits` restrict the author's first position to an alphabetic spelling.
  `unknown` counts spellings absent even individually. `new` counts targets
  absent after `x`. `new_offers` counts the writer's proposed first positions
  absent after `x`. `new_hits` requires an exact match. `first_available`,
  `new_available` and `six_available` count occasions on which some selected
  donor supplied the actual first position, the actual new first position, or
  all six. These are ceilings for a vote on these donors. `multiform` counts
  first-column wins backed by multiple spellings of `y`. A value of −1 indicates
  a diagnostic inapplicable to the comparison.
- `n2`, `n3` and `n6` require that many real positions ahead. `two`, `three` and
  `six` count exact recoveries of that length. `full` includes shorter endings
  only when the writer also places End correctly. `seen6` counts actual sixes
  observed somewhere in training.
- Matched comparisons give `before` for the control and `after` for the trial.
  `changed`, `gains` and `losses` concern the first position. `page_up` and
  `page_down` count articles with positive or negative net changes. `first_up`
  and `first_down` use the first eligible cut on each article within that
  comparison. `letter_up`, `letter_down`, `new_up` and `new_down` refer to
  alphabetic and novel targets. `up6` and `down6` count six-position changes. A
  slash between controls denotes a fallback to the second if the first abstains.
- `.issued.tsv` and `.issued-pairs.tsv` score the physical reply files,
  restoring the literal answer on unchanged cuts. The denominator `eligible`
  includes all qualifying openings at ending width one. `clear` omits paragraphs
  seen entirely or with a shared 32-position run. `aligned_product` and
  `double_alignment` limit attention to the respective ballots' support.
  `changed` takes all changed continuations. First-column differences can be
  fewer if only a tail changed.
- `.ties.tsv` reports the [tie decisions](ties.py). `all` takes all top ties.
  `different` keeps cases where the ranking has at least two distinct support
  levels. `weakest` chooses the lowest support. `equal` also requires equal
  donor counts among all tied choices and thus equal factors for positive
  products. `single` requires one site per choice. `equal_close_letters`
  requires equal counts and two alphabetic compared first positions with
  training frequencies within a factor of two.
- `.swaps.tsv` reports the [exchange](exchange.py). `issued6` counts proposed
  real sixes including when fewer than six positions actually remained. `new6`
  counts those absent from the whole training text. `recovered_new` requires a
  match with the author. `.swap-pairs.tsv` compares decisions on identical
  openings. An eligible choice of `z` must be observed after `x` and have two
  usable articles apart from settings after `x` or `y`. In the `alternatives`
  subset at least two distinct eligible choices exist.

- `.independent.tsv` reports the [independent article check](independent.py) on
  the winning reciprocal transfer. `different` requires four different
  spellings, `separate` additionally requires ten articles and `clear_separate`
  also applies the paragraph overlap screen.
- In `.pairs.tsv`, `pool_alternatives` means at least two distinct first
  positions in the common eligible donor pool. `trial_alternatives` requires the
  same among the trial's actual voters.
- `.novel-types.tsv` counts [distinct recoveries](reuse.py) on the same openings
  as the reciprocal transfer. A pair counts once when the exact author match was
  achieved on at least one specific opening. `.reuse.tsv` shows net
  first-position changes if any one page or final spelling is omitted. It also
  counts just the first eligible cut for each `x` or each final pair `u x`.

## Reading a particular decision

After all writing and the independent article check, supply retained cut numbers
to [trace](trace.py). For example, this pilot command follows one decision
through the original observations.

```bash
python3 -m ai.training.prose.partners.trace --pilot dev 2064
```

This post-processing step uses the original corpus's unlabelled
[paragraph reader](../../corpus/links/lookup.py) for source attribution. It
prints the exact revision URLs. The short case-folded excerpts are adapted from
English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Neither the
page title nor the URL is available to the writer.

## Common support for disrupted comparisons

In `.symmetric.tsv`, a missing decision on either side keeps the `base` answer.
The `all` line measures the entire population where the base answered. It equals
the sum over `both`, `trial_only`, `control_only` and `neither` for request
counts and correct positions. Distinct article counts can overlap.
