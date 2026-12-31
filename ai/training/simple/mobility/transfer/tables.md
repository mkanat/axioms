# How to read the counts

The [reporter](report.py) saves the same selection of rows for each partition.
Each file has a header and tab-separated values. Use `part`, `cohort` and
`edition` before selecting a method. `same` and `different` refer to the
original titles in the [paired collection](../../../corpus/simple/README.md).
`edition` names the target of the question. For either target, Y belongs to the
requested edition and X names a proposed partner from the other edition. X and Y
can each have one, two or three tokens. In all tables `first`, `second` and
`third` mean **cumulative** rounds unless a subset explicitly conditions on the
round of discovery.

## Continuing an unpaired opening

Use `writer.tsv`. The [original writer](plan.md#open-writing) operates on every
nonempty prefix. Read `method` against the named `base` on those identical
openings. The [additional checks](checks.md) describe the exposure and overlap
diagnostics.

| Columns                             | What to count                                                                                             |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `n`, `pages`                        | Openings and distinct target introductions in this subset                                                 |
| `six_real`, `is_end`, `seen_six`    | Six following tokens available, actual next position End, actual six found in either training collection  |
| `answered`, `changed`, `moves`      | Answers issued, changes of next Mass, changes anywhere through six or End                                 |
| `next`, `gain`, `loss`              | Correct next positions, newly correct, previously correct now missed                                      |
| `exact`, `exact_gain`, `exact_loss` | Entire answer correct through six or earlier End and paired changes                                       |
| `six`, `six_gain`, `six_loss`       | Entire six correct on `six_real` openings and paired changes                                              |
| `stop`, `premature`                 | Proposed End at the next position, and how many of those were early                                       |
| `real`, `count`                     | Correct consecutive positions summed over openings, excluding or including correct End                    |
| `changed_pages`, `helped`, `hurt`   | Introductions with changed next words and those with strictly more or fewer correct next words on balance |

A site votes once. It can win one column and lose the next. The surviving donor
records every winning Mass. Unknown endings can lead to abstention, which
receives no credit. The net improvement in the next position is `gain − loss`.
Many changes can exchange one error for another. Overlapping cuts share words
and cannot be treated as independent readings.

| Methods                                | Decision                                                                                                                                                                              |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `local`, `other`, `literal`            | Use exact endings in the target edition's training file, the other edition alone, or both pooled                                                                                      |
| `first`, `second`, `third`             | Accept the nominated transfer on a strict next-position majority from two or more training pages                                                                                      |
| `any_first`, `any_second`, `any_third` | Accept even a single witness without requiring a majority                                                                                                                             |
| `gap`, `gap_backed`                    | On the very same accepted third-round sites, open the gap to any alphabetic occupant of X's width and vote again, optionally requiring a fresh majority                               |
| `outside`, `unpaired`                  | Remove supporting pages for this X and Y, then also exclude all pairs containing both phrases anywhere in their respective editions. Require the same majority among remaining donors |
| `permute`, `swapped`                   | Rotate X in the final dictionary, or rotate proposed origins during recursive discovery                                                                                               |
| `skip`                                 | Let learning skip one unmatched neighbor and match the next Mass                                                                                                                      |
| `weak_first`, `weak`                   | Require two training articles for publication instead of three, with just direct observations or all rounds                                                                           |
| `end_only`, `one_after`, `two_after`   | Require exactly zero, one or two unchanged positions R between Y and the cut, then choose the best qualifying proposal                                                                |
| `contested`, `late_only`               | Apply the main intervention only without a literal majority, or only without any qualifying direct proposal                                                                           |

The `all` subset is unconditional. `clean` uses the common overlap screen,
`clear` also removes twelve-token overlap. `proposed` includes the cases where a
proposed exchange failed the majority requirement. `backed` counts the passages
accepting the primary transfer even when it agrees with Literal. `right_0`
through `right_2` classify the **selected** proposal. That differs from choosing
a proposal under each restriction. `new_true` uses the actual target word to
classify novel placements, while `new_offer` uses the proposal and could be
checked at writing time. `direct` in those subset names means R is empty.
`first_in_page` and `first_link` take only the first accepted intervention per
target article or exchange.

## Assigning two offered words

Use `positions.tsv`, `transitions.tsv`, `joint.tsv` and `within.tsv`. Each
question has two possible assignments. One of those assignments is the observed
one in the text. The chooser favors more supported placements. Ties get half
credit only in summaries. For `positions.tsv`, divide `twice` by `2 × n`. In
every table `win`, `tie` and `loss` retain the raw numbers.

- Positive offsets place the word after Y's right edge. Negative offsets put it
  before the left edge. An offset of zero in the first three tables pools all
  six distances. The primary comparison uses +1.
- The [signed methods](signed.md) use the X positions at the indicated distance.
  `reverse` changes the sign, `farther` goes one place farther in the same
  direction, `elsewhere` admits the five other tested locations and `any` all
  six. `Y_` checks the original spelling in either edition. Each of the four
  exact placements at Y was absent by design.
- The [paired transitions](tally.cpp) report the earlier outcome first and the
  new outcome second. In `tw` a tie becomes a win. In `wl` a win becomes a loss.
  `both_first` retains questions where both Y had a direct partner before the
  recursive passes. `later_origin` is its complement. `first_Y` and `first_page`
  reject an entire question if either of its two origins or pages has already
  appeared at that distance. `disjoint` removes any candidate appearing inside
  an X.
- [The two decisions together](joint.md) have three orders. `Y` uses other
  positions at Y alone. `Y_then_X` uses the named method only on a Y tie.
  `X_then_Y` reverses those priorities. `improved` and `worse` count transitions
  relative to Y alone. `none_Y` means Y supplied zero evidence for every pairing
  in that question.
- [The same-page comparisons](within.md) report `within` for all retained
  questions, `matched` for the subset grouped into legal two-page blocks, and
  `cross` after exchanging half the uses between the two pages. The X results
  use the named method on its own. `y_win`, `y_tie` and `y_loss` describe the
  Y-only decision. `tie_win` and `tie_loss` count how many Y ties X resolves
  each way. With Y first the improvement is `(tie_win − tie_loss) / (2 × n)`.
  Leave an empty group undefined.

`influence.tsv` counts each +1 question **twice**, once for each participating
origin or source article. Use `top` equal to zero for all participants, one for
the most repeated or ten for the ten most repeated. Keep ties at the cutoff.
`keys` counts distinct participants and `uses` counts appearances. When Y tied,
`win` and `loss` count appearances on questions resolved each way by third-round
X. `extra` gives the change in this margin since round one. The ratio of a
group's margin to the overall margin shows the concentration of these gains.
Removing that group of origins could affect both sides of an assignment, so the
ratio need not predict the effect of removal.

## Tie choices and repeated construction

Use `refine.tsv` for [the extra screens](refine.md). The `initial` and `final`
screens require mutually strongest links, using counts when published or after
all rounds. `r2_` fixes R at two. When the literal first column has multiple
most frequent Masses and a terminal Y, `order` uses the original site order,
`after_Y` prefers the most observations after Y, and `shorter` prefers responses
to the ending with its earliest token removed. A method suffix such as `_third`
uses that rule only to resolve remaining ties. In this file all primary measures
are paired changes.

Use `counts.tsv` to check whether the winning Mass is simply
[more frequent](counts.md). These are the same literal ties as in
`construction.tsv`. For each tied Mass, `anywhere` counts all its occurrences,
`before` counts observations immediately before Y, `farther` two positions after
Y, `after` immediately after Y, and `shorter` after the shorter ending. The
`no_end` subset removes questions where one alternative is End. In `phrase`, Y
has two or three tokens.

Use `construction.tsv` for the [multiple-origin experiment](construct.md).
`eligible` contains the literal ties just described. `repeat` changes how long
an alignment must be maintained after the first word. `terminal` adds the
`after_Y` decision at each step. `nearest` adds the first earlier position
outside the matched ending, `columns` up to four earlier positions. `reverse`
and `farther` change the required locations. The three rounds and controls keep
literal positions first, then use X to resolve remaining ties. `merged` gives
positions supported by X and literal positions equal standing. `matched` sums
consecutive correct non-End positions. `full` counts six-token answers,
`new_six` counts those not present in either training file and `new_correct`
those also agreeing exactly with the authors. `first_page` keeps the first
eligible question per article, `all_met` requires at least two additional
origins and a candidate satisfying all of them, and `restored` requires X to
attain such coverage.
