# How to read a count table

There is one directory per corpus partition, `dev`, `calibrate`, `reserve` and
`test`. Do not add their numbers together for the main comparison. The
[procedure](../procedure.md) gives the decision rules and the
[protocol](../freeze.md) identifies the primary checks.

## What the main files count

In `effects.tsv` each row is a method and a comparison on identical openings.
`n` counts openings. `base` is the number of correct comparison answers, `hits`
the number of correct answers for the named method. `changes` counts differing
replies. A gain turns an incorrect answer into a correct one and a loss does the
opposite. Therefore `hits = base + gain − loss`. A changed reply need not be
right in either version. `up` and `down` count articles with positive and
negative net changes, and `max` and `min` are their largest effects, including
zero. `points` and `cluster_se` are change and descriptive standard error in
percentage points, clustering by article. `article_points` gives each article
equal weight.

`all` uses nonempty supplied prefixes. `start` is separate. Most matched
controls compare six real words as well as the first decision and six through an
earlier End. Preserve case-folded spelling and punctuation. In these files,
`same` and `different` refer to the titles of the two introductions,
independently of how well their bodies agree.

- `clear` excludes introductions sharing an uninterrupted run of 16 words with
  training, checking the whole introduction if shorter. `same_run` is its
  complement.
- `first_disagreement` asks just after the first mismatch between supplied
  accounts when read straight through from Start. `first_intervention` asks at
  the first nonempty opening where the paired and independent decisions differ.
- `outside_source` and `outside_training` cover the author's actual six.
  `new_six` requires absence from the ordinary text, supplied prefix and both
  registers in training. `new_clear` applies both restrictions.
- `incomplete_source` excludes articles where the entire Simple opening is
  present continuously in the ordinary paragraph. `missing_last` means the last
  visible Mass was nowhere in that source.
- `joined_interval` covers extended interval evidence. `dictionary` indicates an
  available exchange through the third round.

`exposure.tsv` distinguishes copying and missing a source run. The author's
actual six must have six real positions left. `six_written` counts full replies
even when wrong. `both` means both sixes occur somewhere in the ordinary
paragraph, without requiring the same position. `copy_exact` requires the writer
to have supplied that correct source six. `overcopy` and `undercopy` describe
opposite mismatches. `neither` includes an early stop if the author's six did
not occur in the source. The suffix of an exposure field is the sum of one for
training, two for source and four for prompt membership. Thus `issued_0` counts
new sixes written and `recovered_0` their exact successes. `author_0` is the
number of opportunities to recover one. `correct_i` and `recovered_i` should
always agree. `premature`, `late`, `end_hit` and `abstain` concern the immediate
next decision, not the six.

`free-effects.tsv` covers up to 36 positions at cuts zero, four and eight.
`matched12` is exact agreement on twelve positions for openings with that many
real words left, and similarly for the other lengths. `through` counts complete
exact answers through an earlier End or the 36-position limit. `short_exact`
restricts this to the former. `match` sums the lengths of all continuous
agreements. `end_on_time` concerns length alone. `new6` means the entire reply
was absent from all three places and had at least six words. This differs from
`issued_0`.

`turns.tsv` counts exact recoveries by method. `all`, `new`, `new_letters` and
`new_word` count recoveries among all sixes, new sixes, new sixes using only
alphabetic Masses, and new sixes with at least one word absent even individually
from both supplied texts. In these rows, `pages`, `distinct` and `max_page`
refer to the union of the methods' recoveries. The `gain` rows retain only
paired gains over base. Other columns on those rows count how many of these same
cases another rule also recovered. `new_gain` further restricts them to
previously unseen sixes. The `count`, `first` and `last` families each partition
the gains. The `literal`, `zero` and `positive` families can overlap. `both`
requires a positive movement and a literal intervention. See
[the selection rule](../freeze.md) for `examples.tsv`. Offsets are zero-based.
Examples are short case-folded excerpts of the November 2023 introductions.
Follow their Wikipedia links and the
[source and license information](../../../corpus/simple/) for attribution.

## Intervention tables

- `training.tsv` measures each training condition relative to its own base.
  `pairings.tsv` and `rivals.tsv` directly compare identical author openings
  under different training pairs or rival ordinary texts. In these tables,
  `left` goes with `hits` and `right` with `other`. A positive gain favors left.
  `choice.tsv` in the calibration directory uses `pilot` and `trial` as the two
  stages of the development choice.
- `exchange.tsv` uses ordinary evidence for proposed changes. `preferred` asks
  for more observations of the new wording alone than the old alone. `majority`
  compares new alone to all other observations together. `two` and `three`
  require that many supporters as well. `local.tsv` requires two supporters in a
  stricter [neighborhood](../../mobility/local.md). Each `stage` selects its own
  proposal. `full` asks if the whole proposed remainder agrees. At `after` the
  single proposed resumption is tested.
- `direction.tsv` compares [signed movements](../direction/). `ordinary` is the
  chosen primary paired writer. `new` and `old_new` give exact new sixes for the
  method and comparison only in the main six-position rows.
- `recurrence-point.tsv` and `recurrence-long.tsv` record the
  [introduction and repetition checks](../recurrence/). The reference for gains
  and losses is the original paired writer. The reported outside words are
  spelling checks. The reader scores are independent.

`generated.sha256` contains the identities of generator inputs and sealed
replies under the working tree, with duplicate entries omitted. These files are
large and can be rebuilt by [the commands](../run.md). `results.sha256`
identifies the compact tracked files in this directory.

## Verification from the published totals

The [cross-checks](verify.py) need no generation files. From the repository root
run `python3 -m ai.training.simple.write.results.verify dev`, substituting
another partition as appropriate. The checks include matched counts, the
source-use partition, words and stops of longer replies, and agreement between
the individual-position counts and the free replies. The
[reader check](reading.py) uses the regenerated invented questions. Both are
reporting tools added after fixing the writer. They do not feed back into any
procedure.
