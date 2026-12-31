# Reading the continuation tables

All counts of positions use the [shared case-folded token IDs](../../files.md).
Punctuation, numerals and unfamiliar spellings each occupy positions. A **real**
position means anything except End. A cut is the opening through one visible
Mass, including the final real position of a paragraph. Each cut is a fresh
start. Overlapping cuts can lead to many matches on a single passage. The
[plan](plan.md) gives the exact replay argument.

Read `history_whole_6` as the direct article rule, its whole proposal, and a
commitment of up to six before asking again. `history_column_1` uses the column
proposal and reopens after one. Each writer has all four combinations.

| Name          | Decision at a single opening                                                                                     |
| ------------- | ---------------------------------------------------------------------------------------------------------------- |
| `one`         | [One](../../literal/), the widest consecutive match in training                                                  |
| `strong`      | [Development-selected literal choice](../../literal/strong.py), selected separately for each task                |
| `history`     | [Direct article evidence](../../history/plan.md) from earlier paragraphs and visible prefix, falling back to One |
| `guarded`     | History with the immediate six-position repetition check                                                         |
| `combined`    | [Original combination](../plan.md) of proposals                                                                  |
| `corroborate` | [Later combination](../agreement/plan.md) allowing support even for a choice equal to One                        |

## Agreement and stopping

- `runs.tsv` has one row per decision, stride and real horizon h. `available` is
  the number of openings with at least h further real positions. `hits` agrees
  on those h. `through` uses **all** `cuts` and includes successful shorter
  endings that also got End right. If exactly h real positions remain, the
  answer to `through` does not need to include End yet. `complete` always
  requires correct End no matter how many words remain. `complete_long` counts
  those complete answers with at least h real positions to write. Thus
  `through = hits + complete − complete_long`. `matched` sums the exact initial
  real lengths with no limit before the first disagreement, counting nested
  passages at every successful opening. `complete`, `matched` and `cuts` are
  repeated across horizons.
- `clear` excludes paragraphs fully present in training or sharing any
  32-position consecutive passage there. `first` selects one earliest eligible
  opening per article. `spaced` selects cuts where the zero-based last visible
  index in a paragraph and the paragraph's row number have the same remainder
  modulo h. This fixes disjoint opportunities without using success. `initial`
  restricts to the article's first paragraph, `unseen` to a last visible
  spelling absent from training. Each has a corresponding `_hits` column.
  `articles` counts articles with any hit. `disjoint` is the maximum count of
  nonoverlapping **successful** intervals of length h, obtained by taking the
  earliest finishing hit and then continuing beyond it. Only `spaced` has a
  corresponding prespecified disjoint denominator.
- `ends.tsv` groups by **actual real positions left**, from `from` to `through`
  inclusive. Every opening has one eventual event. These are `wrong` for a real
  mismatch, `early_end` when the writer stopped before the author, `miss_end`
  when it offered a real Mass at the boundary, `abstain`, and `correct_end` when
  it got the whole ending including End.
- `longest.tsv` contains uncapped maxima. Keep the earliest request on a tie.
  Zero without an address indicates no positive-length case. `to_end` requires
  exact End. `absent` asks whether the entire matching run was unavailable in
  every initial source.
- `echo.tsv` compares proposed and actual immediate repeats of the preceding six
  real positions within a paragraph. `trailing_six` is the number with six
  visible. `both_sides` also requires six still to come. `offered` counts
  identical sixes proposed. `offered_on_both` restricts these to `both_sides`.
  `actual` counts reference repeats. `exact_six` counts correct proposals of
  that repeat. `rescued_by_stride_one` counts a proposed repeat where the author
  differed yet reopening each time produced the correct six.

## Availability of the author's continuation

All exposure checks concern exactly the **initial** opening. T is any training
paragraph, E a complete earlier paragraph of this article and P the current
supplied prefix. The passage must occur in one piece without crossing a
paragraph boundary or using an unexposed word. A hit indicates agreement with
this particular continuation. A piece's presence does not by itself identify
what licensed the decision.

- `exposure.tsv` partitions by the exact set of sources containing h consecutive
  positions. `TE`, for example, excludes P. `absent` excludes all three.
  `absence.tsv` examines the latter group from twelve on. `distinct` counts
  different complete spellings, comparing every ID. `new_block` requires a
  missing six among the disjoint blocks starting at +1, +7 and so on. `new_six`
  accepts one anywhere. `new_pair` requires a missing adjacent pair **inside**
  the response. `new_join` tests the pair spanning the final supplied Mass and
  the first new Mass.
- `first.tsv` classifies the first real reference spelling. `words.tsv` checks
  the [whole continuation](controls.md). `alphabetic` requires every position to
  be a word of letters only. `punctuation` and `decimal` mean at least one
  position consisting entirely of that character type. `new_spelling` means an
  unfamiliar spelling occurs. `supplied_new` means all such spellings occur
  somewhere in E or P. `unavailable` means at least one does not. `density.tsv`
  uses mutually exclusive bands for the percentage of alphabetic Masses,
  starting at `minimum_pct` inclusive up to the next band. Here `both` means
  clear and absent.
- `cycles.tsv` counts
  [new passages explainable by a repeating suffix](history.md). `period` gives
  the shortest successful length d with 6 ≤ d < h. Zero denotes no such suffix.
  The special row `h = 0` uses each opening's uncapped longest real success if
  at least six positions long and absent from all three sources at that length.
- `pieces.tsv` and `single.tsv` select exact new passages as described in
  [the passage checks](pieces.md). `letters80` requires at least four fifths
  alphabetic positions, `both` also requires a clear paragraph. `two`, `three`
  and `four_plus` refer to the minimum number of available pieces. `largest6`
  counts those including any available piece of at least six consecutive
  positions. `largest80` requires a piece covering at least four fifths of h.
  `sum_largest` sums their maximum widths over all hits.
- In `single.tsv`, at twelve, `any` means changing one Mass in a passage from T,
  E or P suffices. `training`, `earlier` and `prefix` give overlapping source
  counts. `p1` through `p12` count the possible changed positions. `first` and
  `last` are the endpoint counts, `internal` counts successes admitting any
  internal change and `multiple` means there are several possible positions.
  `none`, `none_articles` and `none_disjoint` describe the remaining successes.
  A change in the width of a single Collection could suffice even when no
  one-position substitution does.
- `interval.tsv` gives the [one-interval check](interval.md) on the same
  twelve-position successes. `group` has the same four screens as `single.tsv`.
  `sample` can be all, `no_single` without a one-Mass alternative, `two_turns`
  where replacements of either issued block by direct evidence would fail, or
  `two_no_single` for the intersection. Only the two original combined writers
  at stride six have the two-turn comparison.
- `internal` counts exact witnesses preserving at least two Masses on either
  side. `equal` and `changed` count those admitting equal or different widths,
  with their intersection in `both_widths`. `permissive` allows the two sides to
  be any length. `none` excludes even a permissive witness. `new_pair` requires
  an adjacent pair inside the answer absent in all the initial sources,
  `separated` requires two such pairs over three positions apart. The latter
  implies `none`. Both include counts of articles and disjoint successes.
- `interval_widths.tsv` counts the original combined whole successes at stride
  six with an internal witness at each specific pair of widths. `X` is the width
  in the available passage, `Y` the width in the answer. `hits` counts the union
  of the source columns T, E and P. A response can have more than one qualifying
  pair of widths.

## Decisions after earlier decisions

- In `paired.tsv`, `base` and `recovered` give real successes before and after
  the switch. `h = End` requires the complete remaining text and the correct
  End. Its `absent` group requires a positive real remainder absent as a whole
  from all three sources. `gains` and `losses` count one-sided successes on
  exactly the same openings. `articles_up` and `articles_down` count articles
  with more and fewer hits. `omit_ten` gives the net change in hits after
  dropping the ten largest positive article contributions, or all of them if
  fewer than ten.
- `reopen.tsv` starts with one successful stride of `first`, then either
  continues or switches to `second`. `initial_match` is the number with that
  first stride correct among the eligible `available` openings. `both`,
  `continue_only`, `switch_only` and `neither` partition `initial_match`. All
  remaining starts have already failed at that horizon.
- `revision.tsv` compares a six-position commitment with reopening every Mass
  for the original combined writer.
  [At the first decisive difference](controls.md), `place` counts from one
  inside a six. `failure` is the event on the losing side. `committed` names the
  source chosen when taking that six and `reopened` the source chosen at the
  different position. `gains` favor reopening. `End` means complete ending
  accuracy.
- `required.tsv`, `twelve.tsv` and `links.tsv` describe
  [new exact combined responses where the simple cyclic explanation fails](follow.md).
  `multiple` counts passages where replacing the committed words by direct
  article decisions would fail at two or more separate turns. `every` requires
  this at each turn. `several_sources` requires at least two distinct kinds of
  combined choice among the turns needed. `multiple_vs_one` repeats the first
  comparison with One. `complete` means this opening also went on to the correct
  End.
- `twelve.tsv` gives both selected sources for stride six. `history` and `one`
  identify which turn or turns require the combined decision against those
  alternatives. `links.tsv` records the combined source at the first new
  internal pair, counting the second Mass's position inside the current
  commitment. Position 0 tests the join with the prompt separately.
- `adjacent.tsv` checks the [two individual Masses of that new pair](pairs.md).
  `inside` refers to the first new internal pair and `join` to the pair across
  the opening. `letters` requires both Masses alphabetic, `known` requires each
  separately observed in training, and `both` requires both tests. Columns
  ending in `_both` count clear successes, distinct ordered pairs, articles and
  disjoint successful passages among those satisfying both tests.
- `adaptive.tsv` uses [the six changing commitment rules](adaptive.md). Its
  `h = End` requires the full exact ending, with one possible nonoverlapping
  success per paragraph. At that endpoint `absent` requires a positive real
  remainder absent as a whole from T, E and P. `adaptive_pairs.tsv` compares
  each choice to whole with stride six and column with stride one on the
  corresponding decisions.
- `reach.tsv` gives [upper bounds](reach.md) on the number of successful
  openings when the examiner chooses between two issued replies from the same
  family. `fixed` counts the union of successes of the four fixed voice and
  stride choices. `tested` adds all the changing commitments where available.
  `one` and `six` allow switching voices at a fixed stride. `either` is their
  union. `mixed` allows choosing both voice and stride (one or six) again at
  each decision. `any` also allows intermediate strides. None of these unions
  counts an opening twice. `new_nonperiodic`, `articles` and `disjoint` describe
  successes under `any`. The first requires that the response be absent from T,
  E and P and fail the [suffix repetition test](history.md).
- `retain.tsv` measures
  [how much of the original alignment could remain](retain.md) in any source.
  The four groups of successes are `kept` (D = 0), `one` (D = 1 within the
  initial width), `several` (2 ≤ D ≤ initial width), and `inside` (D exceeds
  that width). `empty` counts successes with initial width zero. `outside`
  counts successes that even the most favorable choice in the direct article
  family could not achieve. It equals `outside_kept` plus `outside_one` plus all
  of `several` and `inside`. A writer name ending in `_possible` is the set of
  attainable successes from `any`, including the two proposed answers in that
  family and every allowed timing.
- `examples.tsv` gives the [selection of a worked example](examples.md). `both`
  requires the two combined whole decisions to be needed against the two
  corresponding article proposals, among the clear passages of at least four
  fifths alphabetic positions with no one-Mass alternative. `either` keeps that
  screen and requires just one or more such decisions. `new` keeps all the
  nonperiodic new exact twelves of this writer. `example` and `miss` give
  request numbers. `revision` identifies the version of the article.
- `checks.tsv` summarizes [live replay](reproduce.md). `fixed` uses only
  systematic prompts. `extra` is selected for verification. `steps` counts
  issued choices, `compared` those up to and including the first disagreement,
  `short_end` correct endings with one to five real Masses, `twelve` exact runs
  of at least twelve, and `at_limit` exact runs truncated by the verification
  limit. These sampled counts serve as checks.
