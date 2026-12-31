# Reading the return checks

Use the [grouping plan](plan.md) for the rules and the
[order checks](sensitivity.md) for the additional comparisons. The
[reproduction commands](reproduce.md) build the tables from the issued replies.

## Paired changes

Each [comparison](results/comparisons.tsv) places `after` against `before`. A
gain means only `after` was correct. A loss means only `before` was correct.
Changed replies with neither correct contribute to the change count. Forward
uses earlier training addresses first. Reverse uses later addresses first. Whole
chooses among entire proposals. Columns votes one position at a time, keeping
only contributors who supported every earlier winning column.

| Fields                         | Count                                                                                                               |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| `openings`                     | All nonempty openings, including cuts immediately before End                                                        |
| `six`                          | Openings with at least six subsequent tokens before End                                                             |
| `changed1`, `gained1`, `lost1` | First position only, including End                                                                                  |
| `changed6`, `gained6`, `lost6` | Exactly six real positions                                                                                          |
| `clear+`, `clear-`             | Six gains and losses after excluding a fully matched paragraph or a shared run of 32 positions                      |
| `new+`, `new-`                 | Six gains and losses when the **author's** six never occurred in training                                           |
| `first6`, `first+`, `first-`   | Six eligible, gained and lost at the first different reply on each article, chosen before checking remaining length |
| `pages+`, `pages-`             | Articles with more gains or more losses on all eligible sixes                                                       |

An answer can end early and miss a six. A correct End is a next-position hit. A
six containing punctuation is eligible. `clear` and `new` are separate filters.
In the earlier introductions `new` refers to the training introductions, while
`clear` also screens for overlap with article bodies.

The writer uses the literal answer unless the earliest winning contributor under
the given order proposed a transfer. `raw_` writes the actual winner without
that fallback. `any` accepts a `written` winner if _any_ of its contributors
proposed a transfer. `late` uses the literal winner's proposal at every cut,
whether or not `position` selected a transfer.

## Reasons for a change

The [whole-vote groups](results/groups.tsv) split the paired counts as described
in the [supplement](sensitivity.md). `positions` is the first merge, from raw
position to raw Mass. `boundaries`, `marked_first` and `unmarked_first` divide
the second merge, from raw Mass to raw written, by whether all, the first or
only later supporters made a transfer. `strict` requires no tie for first place
in either vote.

The `gate_` rows divide position to written changes **with** fallback. The
middle field names the rules whose first contributor made a transfer. The ending
says whether both raw spellings agreed. Each category counts first changes and
article signs separately. One article can appear in several categories. The last
four fields are request numbers for the first gain and loss after the paragraph
screen and for the first such examples also passing the six-position novelty
screen. A dash indicates no example.

The [precedence table](results/precedence.tsv) pairs the two orders on the same
active sixes. It compares `position` with `written` under the given fallback
(`gated`) or with none (`raw_`). Each column records `1` for gain, `-1` for loss
and `0` for no change in correctness. Missing cells have zero observations.

## What reached the vote

The [indicators](results/indicators.tsv) use all active One requests, including
short endings. `affected` counts cuts with any pair. `marked` counts position
wins with a transfer. `same_as_literal` compares those replies with the literal
winner. `same_as_own_donor` compares them with the selected training site's own
continuation. `same_as_own_donor_partial` counts such cases where only part of X
fits. An unmarked position winner different from the literal winner contributes
to `changed_unmarked`.

`written_mixed` counts winners with both transferred and literal contributions.
`written_earliest_unmarked` counts such wins where fallback discards the new
vote. The original literal reply can already agree with it.
`offset_different_spellings` counts winning groups whose members proposed
different words. `identity_X_equals_Y` counts identity winners whose first
contributor aligned unchanged spellings.

In the [audit log](results/audit.txt) each `Report` contains one source's
**sampled** site visits and independently recovered decisions. The four fields
before `Report` after the dataset name are the split, source, divisor and total
openings in the split. `matched_sites` counts sites with a pair, `nominated`
counts requests with a pair, `last` counts pairs whose second Y starts at
position six and `short` counts pairs where X would extend past it.
`above_signed_limit` counts training origins at or above 2³¹. The separate
marked-reply lines and forward-record checks cover their full ledgers.
