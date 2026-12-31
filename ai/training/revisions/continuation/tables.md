# Reading these results

Each tab-separated report covers a single writing split. A request means a
nonempty visible opening before one next answer. Almost all the breakdowns
overlap. Combine counts only for explicit partitions. Within a table the same
group name always has the same scope. Across tables check the scope below.

## Independent openings

In `scores.tsv` each row compares one rule with the author's actual answer.

| Column                | Meaning                                                                               |
| --------------------- | ------------------------------------------------------------------------------------- |
| `pages`, `n`          | Contributing pages and opportunities, including the decision before End               |
| `n2`, `n3`, `n6`      | Opportunities with at least two, three or six real tokens still to come               |
| `issued`              | Non-abstentions, including a predicted End                                            |
| `first`               | Exact next answers out of `n`, including an immediate End                             |
| `two`, `three`, `six` | Exact prefixes out of `n2`, `n3` and `n6` respectively                                |
| `full`                | Exact answers out of `n` through position six or the first End, whichever comes first |

For shorter targets `full` requires the End in the correct position. A six-token
hit does not require guessing what comes seventh. Every denominator keeps wrong
answers, including an abstention. See [the construction](design.md) and the
[main and secondary comparisons](plan.md) for the 44 rules.

`paired.tsv` compares two named rules on those same openings. The suffixes 1 and
6 identify the next and six trials. `diff` counts actual changes in the answer,
`wins` and `losses` are exclusive hits by `a` and `b`. Equal replies and two
different errors earn neither. `pages` counts participating pages, `up` and
`down` the pages where `a` has a positive or negative balance, `high` and `low`
the extremes of the page balance including zero. `nn`, `mm`, `mn` are sums of
squares of the page opportunity counts, squares of the page differences in
correct answers, and their products. [The summary](summary.py) checks all
contrasts against the individual scores. `intervals.tsv` reports selected
[page-clustered intervals](plan.md) in units of a proportion. Multiply by 100 to
read percentage points. Degenerate intervals, especially on tiny groups, are
uninformative.

### Groups in these three tables

| Name                                             | Scope                                                                                                                          |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------ |
| `all`                                            | Every opening of every available paired lead                                                                                   |
| `visible`, `first_visible`                       | A change already visible, or the first such opening on a page                                                                  |
| `same_so_far`, `before_change`                   | No difference yet, or the subset whose actual next answer will differ from the old position                                    |
| `same_lead`, `altered_lead`                      | Identical or different complete case-folded token sequences                                                                    |
| `missing`, `first_missing`                       | Latest visible Mass absent from the old lead, or the first such case on a page                                                 |
| `offered`, `no_offer`                            | Missing Mass with or without access to the primary positional vote                                                             |
| `first_offer`, `first_switch`                    | First eligible vote on a page, or first one differing from the baseline whole reply                                            |
| `old_positions`, `literal_only`                  | Eligible votes returning to the old lead or giving six literal positions including any End                                     |
| `now`, `after_extra`                             | Return immediately or after emitting additional words                                                                          |
| `first_at_return`                                | First eligible proposal for each distinct predicted _current_ position of return per page                                      |
| `insert`, `equal_span`, `different_span`         | Proposed returns skipping zero old positions, skipping as many as the total proposed new interval, or another positive number  |
| `one_vote`, `several_votes`, `several_pages`     | One retained voter, several voters, or at least three different pages among them                                               |
| `tied`, `untied`                                 | Several proposals have the highest support, or just one                                                                        |
| `alpha_answer`, `alpha_last`                     | Next answer or last prompt Mass is alphabetic                                                                                  |
| `early`, `transition`, `later`                   | Eligible votes by date of the supplied newer revision, before October 2023, through December 2023 or January 2024 onward       |
| `clear`, `both_clear`                            | No complete or 32-position match anywhere across either training lead stream, checking the new lead or both leads respectively |
| `outside_training`, `outside_old`, `outside_all` | The actual six are absent from both training streams, absent from this old lead, or absent from both and the visible opening   |
| `offered_new_pair`, `offered_new_join`           | The last visible Mass and one or six real author tokens form a unit absent from training and the visible opening               |
| `tie_old`, `earlier_pair`                        | More than one longest old ending, or that tie plus a previous pair of aligned positions                                        |
| `changed_again`, `isolated`                      | Restored origin produces a different whole reply, or just one matching old terminal Mass with a nonzero gap                    |
| `recurrence`, `neighbor`, `neighbors`            | A visible earlier change can be reapplied, with zero or more, at least one, or both edges matching                             |

The prefixes `offered_` and `visible_` generally further restrict a group. The
[additional checks](checks.md) describe `answer_`, `unknown_`, elapsed positions
after a change, and the other special groups. Most rows from `old_positions`
through `later` above refer only to eligibility for the main vote.
[The scorer](score.cpp) is the exact membership definition.

## Choosing a rule

These names refer to [actual responses](writer.hpp) on **every** opening. The
[design](design.md) defines the two origins, gap and vote. A column rule takes
the most frequent next occupant, retains just voters agreeing so far and
continues this way. A whole rule takes the most frequent entire reply. Both can
stop at End.

| Direct comparison         | Source                                                                                                  |
| ------------------------- | ------------------------------------------------------------------------------------------------------- |
| `absolute`                | Copy at the visible length from Start. Predict End at exactly the old length and abstain beyond it.     |
| `early`, `recent`, `near` | Continue the first, last or nearest occurrence of the longest matching old ending. Abstain without one. |
| `held`, `substituted`     | Continue at the last ordered old origin or advance it by the new gap, capped at End.                    |
| `literal`, `columns`      | Current training leads alone, whole or column votes.                                                    |
| `aligned`                 | Use `held` at zero gap, `literal` otherwise.                                                            |
| `older`, `same_width`     | Use `near` when possible, otherwise `held` or `substituted`.                                            |
| `base`, `base_col`        | Use `near`, otherwise `literal` or `columns`, otherwise `held`.                                         |

All other rules keep `base` outside their stated conditions. Names ending in
`_col` use `base_col` instead. So does `isolated`. The following rules apply at
an **eligible** paired vote.

| Paired comparison                  | Decision                                                                                                                                         |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `marked`, `marked_col`             | Count positional proposals, then spell out the winner.                                                                                           |
| `supported`                        | Use the longest panel with at least three pages, if available. Three pages need not support the winner.                                          |
| `raw`, `late`                      | Count literal replies from the paired panel, either leaving the chosen text intact or transferring positions from the winning witness afterward. |
| `donor`                            | Return the literal words of the witness that won the positional vote.                                                                            |
| `rotated`                          | Change which old text each voter compares against by rotating the old tails among retained voters.                                               |
| `zero`, `equal_width`, `displaced` | Keep literal positions intact. Alter a return to skip no old words, as many as the proposed new interval, or one more than chosen.               |
| `immediate`, `guarded`             | Adopt `marked` only on an immediate return to the old text or on any such return inside the six positions, respectively.                         |

The [additional rules](plan.md) ask about other openings.

| Other comparison                         | Decision                                                                                                                                                                              |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bridge`, `bridge_col`                   | Use a literal join found in a current training lead when the last Mass is absent from the prompt's old paragraph and the gap is at most six.                                          |
| `previous`, `reflected`                  | Resolve ties among longest old endings by carrying the latest displacement from before that ending forward, or reversing it.                                                          |
| `signed_slots`, `unsigned_slots`         | Resolve the same ties by comparing the remaining prompt Masses at the same signed distances, or allowing either side.                                                                 |
| `pair_hold`, `pair_width`, `pair_mirror` | Break a tie only after a prior adjacent pair. Hold the old origin before the ending, also advance by the intervening gap, or reflect the first displacement.                          |
| `restored`, `restored_col`               | Start with `marked` or `marked_col`. Allow another placement at zero gap when the old origins agree and a three-page panel has a strict whole majority. This includes exact openings. |
| `isolated`                               | Use a paired column vote for positive gaps up to six where the longest old ending is a single Mass.                                                                                   |
| `repeat`, `edge`, `both`                 | Reapply a previously visible change, requiring zero, one or both agreeing edges.                                                                                                      |
| `wrong_y`, `wrong_at`                    | Shift the new text from the earlier change, or the position of reuse, by one. The reply can stay unchanged.                                                                           |
| `combined`, `combined_col`               | Follow the priority order in the [plan](plan.md#separate-tests), combining some extensions.                                                                                           |

## Repeated writing

`long.tsv` counts once per generated draft, including drafts that stop
immediately. The first opening after a visible change is called
`first_difference` here. It is identical to `first_visible` above. `fifth` uses
the fifth visible Mass. `_matched` groups admit only pages whose old length
occurs on at least one other page. Compare `wrong_old6` on those groups.
`author` is the reference text, truncated at the same limit.

- `tokens` counts all emitted words. `first` includes an immediate correct End.
  `end` and `abstain` count decisions to stop that way within 36 positions.
  `early` counts an End before the author's End. `beyond` counts more words than
  the author had left.
- `end_cases` counts prompts with fewer than 36 tokens to go. `entire` requires
  the entire suffix and exact End. `repeat` counts drafts with a new immediate
  adjacent repetition of a block of three through twelve positions, including
  repetitions across the cut.
- At `k` of 6, 12, 24 and 36, `n` counts real targets, `hit` exact answers,
  `unseen` targets missing from both training lead streams and both supplied
  inputs, `matches` hits among these unseen targets, `wrote` actual drafts
  reaching this length and `fresh` issued drafts absent as complete strings from
  training and the inputs. The [swap caveat](checks.md) applies.

The suffix `1` or `6` in a writer name counts positions emitted before asking
again. For instance, `marked1` uses only the first word of a whole positional
vote. `marked_col1` takes the next word from a column vote. `current6` uses
`literal`, and `copy` follows the start selected by `older` straight through the
text. `wrong_old6` runs `marked6` on a length-matched swap. After the first
eligible `marked6` proposal, `once6` uses `base6`, `origin6` stays with the
selected source, and `donor6` stays with the training witness regardless of
source. See the [construction and controls](checks.md#repeated-generation).

`draft_pairs.tsv` includes only real author positions at the given width. Its
`changed` column compares the two actual sequences through that width, even when
one or both stop early. It reports exclusive wins and losses, differences in
proportions and corresponding descriptive intervals with one cut per page for
that group.

## Other checks

- `origins.tsv`, `paths.tsv`, `arms.tsv` and `masked.tsv` compare two decisions
  on the very same requests. `n` counts all, `targets` counts questions with six
  real following tokens. `changes` is the number of differences in the actual
  replies and `hits`, `control`, `wins`, `losses` count the two successes and
  the exclusive successes. See [the controls and populations](checks.md). An
  absent proposal uses the indicated fallback.
- `novel.tsv` on the main eligible votes and `spelling.tsv` on long drafts
  distinguish `targets` with enough future words from `replies` that actually
  reach that length. `exact` and `baseline` use targets. `new_target` and
  `new_reply` count the subsets of each with at least ten letters and no
  occurrence even after removing every nonletter. `new_exact` and `new_base`
  count successes among those new targets, still requiring exact _tokens_.
  `new_pages` counts pages with such an exact principal hit. `token_` applies
  the simpler whole-token absence check. The comparison is `marked` against
  `base` for six and `marked6` against `base6` for longer drafts.
- `external.tsv` uses the [full prose archive](../../prose/files.md) as a second
  literal source. `one` and `three` are its full ballots, `leads` the literal
  current lead vote in this experiment. `base_full` uses the same nearest old
  ending as `base` and otherwise the full prose decision when available.
  `adopted` replaces that decision only on eligible paired votes. The `_col`
  forms use columns. The last eight columns repeat the same paired comparison
  within each group for `adopted_col` against `base_full_col` on next and
  `adopted` against `base_full` on six. Here `clear` screens the entire new
  paragraph or a 32-position run against all training prose. `unseen_target`
  screens eligible author sixes against the full 2026 prose, `unseen_everywhere`
  also excludes both training lead streams and both supplied texts and
  `unseen_everywhere_letters` further adds the pure-letter check within the lead
  study. The full external prose screen itself uses exact tokens.
- `rename.tsv` totals the [single-position interventions](rename.cpp). `returns`
  counts eligible old returns, `changed` successful interventions and `outside`
  the subset also permitting a control beyond the emitted span. A failed reply
  comparison terminates evaluation.
- `audit.tsv` records the [direct checks](reproduce.md#checks) performed on the
  issued files. All comparisons in that report must agree exactly.
