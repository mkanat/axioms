# Reading the tables

All checked-in tables are counts. Query strings, training text and per-article
replies stay in the [working files](../reproduce.md). The
[publication script](../archive.py) verifies SHA-256 records of the raw ledgers
before copying summaries. Under each split, `replies.sha256` lists the relative
paths and digests of the raw files needed to check a replication.

The [checkpoint](../../CHECKPOINT.md) lists the development records saved at the
pause. The three additional outputs `novel.tsv`, `combine.tsv` and `proof.tsv`
below describe unfinished comparisons. Their development counts are still
pending.

## Standard fields

`requests` counts observations and `pages` counts articles. A blank prompt
contributes at most once, while a visible opening contributes once per cut.
`next` includes an immediate End where appropriate. `exact` requires every
remaining word in order and a correct terminal decision. `ends` counts the
opportunities to stop immediately. `exact_end` and `early_end` count correct and
premature stops. `correct_length` requires the correct length and an observed
terminal decision. `passed` and `limited` count abstentions and reaching the
cap.

Each comparison is paired against a specified earlier reply. `different` counts
changes of state or spelling. `gain` counts exactly correct replies where the
earlier one was wrong and `loss` the reverse. Similarly `gain_next` and
`loss_next` concern the very next position. `pages_up` and `pages_down` count
articles with a net gain or loss. `net_without_best_ten` subtracts the ten
largest positive article contributions. It can be negative.

## File guide

| File                                                                                                                                | Earlier reply or denominator                                                                                                                                                                                                                                                                                                                                                                           |
| ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [blank.tsv](dev/blank.tsv) and [prefix.tsv](dev/prefix.tsv)                                                                         | Original trial versus `shared`. `pairs` requires both fields present. `all` keeps every label. `outside` requires that the whole short description does not occur as a consecutive part of the supplied paragraph. `long` requires six Masses. `before` and `stop` separate cuts with remaining words from cuts at End.                                                                                |
| [moves.tsv](dev/moves.tsv)                                                                                                          | Only cases where the winning `repeated` contributor actually changed. Compare with writing its original short row, `donor`. Several groups overlap.                                                                                                                                                                                                                                                    |
| [concentration.tsv](dev/concentration.tsv)                                                                                          | Net gain by recipient intervals or the unchanged parts of the short row with changed intervals left empty. Here we remove the best one and ten **wordings**.                                                                                                                                                                                                                                           |
| [scale.tsv](dev/scale.tsv)                                                                                                          | Each step compares the same prompt against the next smaller training set. Step 100 is the smallest and compares to itself. Within-size comparisons for [step 100](dev/scale.100.tsv) and [step 10](dev/scale.10.tsv) use `shared` at that size.                                                                                                                                                        |
| [again.tsv](dev/again.tsv)                                                                                                          | `all` uses the original `repeated` reply. `paired` compares the specific controls identified by [the iterative scorer](../again/run.py). `first_change` follows the first changed contributor in rank order.                                                                                                                                                                                           |
| [breadth.blank.scores.tsv](dev/breadth.blank.scores.tsv) and [breadth.prefix.scores.tsv](dev/breadth.prefix.scores.tsv)             | Each [breadth condition](../breadth/plan.md) versus the original `shared`. `reopen` here uses the broader two-flank pool, unlike `reopen` in the original tables.                                                                                                                                                                                                                                      |
| [breadth.blank.contrasts.tsv](dev/breadth.blank.contrasts.tsv) and [breadth.prefix.contrasts.tsv](dev/breadth.prefix.contrasts.tsv) | In these two files only, `rule` names the **earlier** reply. The new reply is always `selected`. `whole_prefix`, `changed_origin` and `literal_needed` distinguish the three routes taken by `tail`.                                                                                                                                                                                                   |
| [direction.tsv](dev/direction.tsv)                                                                                                  | `prior` names the comparator. `last` counts the final Mass in reading order. `new` means a spelling absent from the local candidates. `changed_length` counts articles with at least one revision of estimated length.                                                                                                                                                                                 |
| [support.tsv](dev/support.tsv)                                                                                                      | The [possibility check](../support/plan.md) measures available positions using the correct description. `whole` counts articles with a complete witness. `several` requires at least two. `elected` uses the ordinary unweighted vote, including any separately counted literal fallback.                                                                                                              |
| `novel.tsv` (pending)                                                                                                               | [Unseen proposals](../direction/handoffs.md), exact outcomes, and minimum numbers of contributing runs. `local` and `unseen` refer respectively to candidates for that article and the full source inventory. `both` counts their intersection. `letters` counts unseen proposals made entirely of alphabetic tokens. The final witness fields are defined only for the original unaltered candidates. |
| `combine.tsv` (pending)                                                                                                             | [Two-source comparisons](../combine/plan.md) against `prior`. `issued` includes the misses from abstention. `offered` includes only cases with a construction. `fallback` keeps the original selection on abstentions. All other groups restrict offered cases, and overlap.                                                                                                                           |
| `proof.tsv` (pending)                                                                                                               | The separate [backward search](../combine/certify.py) counts all issued requests, whether labelled or unlabelled, and checks every retained donor on `formed` proposals.                                                                                                                                                                                                                               |
