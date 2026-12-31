# How to read the tables

The questions use [paired Wikipedia introductions](../../corpus/simple/plan.md)
as two descriptions of a subject. Each introduction is one component for the
purposes of the [paper](../../../symbols.md), even when it contains several
sentences. Punctuation occupies positions. A word here can be one punctuation
token. Mass comparisons use Unicode case folding, except for the original-case
test of which positions to hide in the alignment search. None of the programs
learns from the judgments.

## What enters an observation?

The main position and construction tables use only the equal-title cohort. Keep
the 153,600 training rows that pass the
[complete overlap screen](../../corpus/simple/plan.md#overlap-and-rivals). An
entire article supplies at most one witness per particular cell, even if two of
its positions would support that same observation. The independent check for
sharing two neighboring Masses in the number reading panel and the search for
complete continuations in earlier training use **all** 154,231 equal-title
training introductions. These checks have no vote in the writing procedures.

- A four-digit Mass is exactly four ASCII digits, including any leading zero. It
  may name a date, a quantity or something else. In training take two spellings
  appearing once each in **both** accounts. A candidate pair of accounts must
  share at least two such spellings. Take one pair per article.
- In the [controlled exchange](plan.md#same-numbers-different-positions), the
  focal value `x` occurs among the first 36 Simple positions and both `x` and
  `y` occur once each in the ordinary opening. The other value `y` need not
  occur in Simple. Require neither value in the supplied Simple prefix. Keep
  ordinary introductions up to 192 tokens. Exclude the display marks `□`, `⟦`
  and `⟧` from both original accounts. These are different eligibility
  conditions from those in training.
- Group `both` has entire three-position witnesses for both alternatives in the
  same Simple frame. In `separate` the left and right witness requirements are
  met, possibly in different articles. Next come `left` and `right` at the same
  priority, then `neither`. Empty outer positions stand for the boundary on that
  side.
- All evaluated questions pass the complete overlap screen. Wrong answers in the
  [alignment task](plan.md#a-different-description-of-the-same-subject) can
  still come from paired training or the evaluated partition. We use only the
  published opening ledgers. No subject metadata, overlap outcome or page
  identifier enters a signed count.

The shuffle takes SHA-256 of UTF-8 fields separated by single tabs, starting
with `simple-read-v1` followed by a purpose string. An article is
`split.cohort.row` with zero-based row number in the original split. Sort
digests in ascending order unless taking a residue. For `training` append
article and ordinary position, then take the two least digests. For `half`
append article and use the integer digest modulo two to put the page in A (zero)
or B (one). A includes 15,158 pages, B 15,253. For `site` append article, target
position and the two ordinary positions, in `x` then `y` order. Choose the least
digest before checking training witnesses. The [reader](packets.py),
[number](number.py), [writing](generation.py) and [alignment](relation.py)
selectors give the remaining purpose strings and ordering rules.

## Position recovery

In the private `positions/SPLIT.tsv` ledger, the four counts `a b c d` give
these alternatives, in the displayed order.

| Simple origin      | Earlier ordinary position | Later ordinary position |
| ------------------ | ------------------------- | ----------------------- |
| Intended value `x` | a                         | b                       |
| Second value `y`   | c                         | d                       |

The public tables count outcomes of a comparison across articles. In the
training replay and the [disjoint windows](unshared.md), Simple origins are in
their printed order. In the targeted task the second row is available only if
there is exactly one Simple `y`. It must occur after `x` because the opening
withheld both. The `secondary` group keeps those articles when comparing the
first row by itself.

- `single` asks whether `a` or `b` is larger. `sum` asks whether `a+d` or `b+c`
  is larger. `strict` requires the **smaller** of the two preferred counts to
  exceed the **larger** of the two competing counts. A tie or disagreement
  leaves this stricter procedure unresolved.
- `win`, `tie` and `loss` count articles. An unresolved comparison receives half
  credit in `rate`. The `earlier` and `later` columns condition on the true
  position of the first value. `equal_rate` gives each order half the weight,
  even if one order is rare. A dash means the quantity is undefined. `balanced`
  goes further by also equalizing which four-digit spelling is smaller in its
  [four cells](balanced.md).
- `first` chooses the earlier position. `nearest` compares distances from the
  start of each account. `smaller` reads the two ordinary spellings. It is an
  ordering diagnostic on the original text. Choosing the same spelling after the
  exchange would then fail. All the other position procedures give the same
  choice of **position** after exchanging the two values.
- In `signed` count literal agreements at equal offsets among the six preceding
  positions. `mirror` reverses the ordinary offsets. `continuous` stops at the
  first missing or different preceding spelling. `unordered` compares the same
  two sets of six preceding positions as multisets. For each spelling it counts
  the lesser multiplicity. Mixed tokens containing any digit are omitted along
  with entirely numeric tokens. Gaps keep their positions.
- In `actual` each Simple prefix position up to six steps away can receive
  support from any ordinary neighbor at a signed offset of up to six steps
  either way. Two articles in A must have witnessed the pair of spellings at
  those two offsets. Count each supported Simple position (`forward`) and each
  supported ordinary position (`back`) once, then add these two counts. `pairs`
  counts all connections. The separate alternatives use one witness
  (`one_article`), identical spellings only (`equal_mass`), unequal spellings
  only (`changed_mass`), only letters (`letters`) or suppress both offsets in
  the witness table (`anywhere`).
- `crossed` exchanges A's assignments and `ordinal` assigns them by order.
  `second` adds those B pages where `actual` gave a strict decision, using its
  decision as the new assignment. `opposite`, `by_order` and `revealed` give
  those same articles reversed, order-based and actual assignments.
  `all_correct` adds **all** B articles with actual assignments.

Each `_changes.tsv` for positions gives transitions between outcomes. `wl` means
a correct decision became an incorrect one, `tw` means a tie became a win, and
so on. `delta` is the change in rate from the named first procedure to the next,
`se` the paired standard error. The `equal` versions give each order half the
weight. See the [assumptions](checks.md#dependence-among-questions). Subgroups
can overlap and should not be added.

## Disjoint words and gaps

`unshared.tsv` uses the same orientation columns. At question time withhold
every shared alphabetic spelling across the four windows. `no_removal` means the
alphabetic vocabularies were already disjoint. `four` requires some words in
every window. `fresh` compares the whole ordered quadruple of surviving signed
windows to A and B, keeping only the first occurrence after the `fresh` shuffle
among previously unseen quadruples.

Here `A` uses signed witnesses with more support under the intended alignment
than its deliberate reversal. `literal_extension` adds B articles admitted by
the strict `unordered` comparison. To try other additional observations,
`reverse_extension` reverses those assignments, `order_extension` uses their
order and `reveal_extension` uses known assignments. `projected_extension`
instead admits B cases where masked questions yield strict agreement under A.
After admission, count the **full alphabetic observations** of these pages. The
mask is applied to each new question.

`anywhere` and `occupancy` drop the offsets and the spelling respectively from
the enlarged set of training observations. In both cases test only the positions
left by the mask. `swapped` reverses the support comparison. `repeated` requires
two articles without the reversal comparison. `mirror` reverses the ordinary
offsets at query time. `unrelated_spelling` requires different first two and
last two letters, using the full string for shorter words. `familiar` requires
each signed spelling to have occurred in any of the four contexts on at least
two A pages.

`gaps.tsv` applies the mask **during training as well**. The
[additional controls](gaps.md) even allow an empty row to be evidence.
`partners.tsv` asks which of two ordinary articles corresponds to which Simple
article, given the orientation of the two roles. Its unit is a disjoint pair of
pages. All eight windows use the same shared-spelling mask. `support` uses each
account's sum over the two intended roles. `margin` subtracts the support for
the other arrangement. A strict decision here requires four account-level
preferences, each formed after combining two roles. A summed win can arise by
exclusion when only one account still has useful words.

## Writing through a value

In `carry.tsv`, `early` gives how many actual words before the intended number
were also withheld. `both_positions` asks only whether each version printed the
right value at that location. `exact_both` also requires all unsupplied words
through it. `new_2` and `new_4` require the last two or four words through that
value to be absent as a continuous run from the ordinary account. `square`
records the actual square token issued in the withholding control.
`exact_both_no_recall` requires exact success in the two main conditions and
neither value at that position on withholding. `identical` is exact equality of
original and exchanged full replies including their stop. The
[live prompts](carry.py) are shuffled by article, cut and condition. The
source-free comparator must be unchanged across all three versions.

In `collections.tsv` and `competition.tsv`, the stronger
[four-word instruction](collections.md) supplies the output length and the shape
of its final symbol. `exact` requires the intended ordinary position and all
three preceding words. Proposals that tie at distinct origins or on different
spellings pass. A movement counted under `moved` must be present in **every**
best-supported pattern for the winning words and position. `possible_movement`
in the [competition check](competition.md) takes any admissible pattern for the
intended result. `outside_train` compares a three-word sequence to all
consecutive runs in the Simple training introductions. The `live_` rows compare
a writer given less information. They help interpret the task difficulty.

## Reading judgments

The original [reading plan](plan.md) and the
[allocation revisions](allocation.md) define the information a reader sees.
Outcomes usually require both readers to agree on a particular category. An
ambiguous judgment is different from two disagreeing judgments. Each
`_agreement.tsv` includes the category counts from the two assigned readers
ordered by packet number. `positive` gives twice the joint count divided by all
votes for that category. A dash indicates no votes. `exact` is agreement across
the entire axis or, in the `all` row, across the whole response.
`_marginals.tsv` counts each reader separately. `_repetition.tsv` shows how many
article options led to the same displays. The ratings of an identical flow
display count once for agreement and recur as needed in article totals.
`_introductions.tsv` and `writing_exposure.tsv` give
[overlap checks](exposure.md).

- `relation.tsv` uses [identity and relationship](relation.md) codes. `U` is
  uncertain identity and `uncertain` is uncertain relationship. `related` admits
  either K or T from each reader. In `geometry.tsv` the first letter in a column
  gives which wrong alternative scored higher under the stated overlap
  comparison. The second gives which obtained the specified joint reading. `h`
  favors the hidden positional search, `b` the unordered alternative and `t` a
  tie. `written` allows a signed displacement. `reversed_order` reflects one row
  first.
- In `writing.tsv`, `clean` requires G and neither U nor C from each
  [source reader](grounding.md). `fluent` requires a score of 2 from both
  [flow readers](flow.md). `all_three` additionally requires both to find the
  continuation plausible. `easier` needs positive evidence of comparable content
  that both source readers found easier to read. `new` requires nonempty wording
  other than the author reply and no complete run of those words in the supplied
  ordinary source. `any_` counts a flag raised by either source reader. Passes
  earn no affirmative credit.
- `number.tsv` and `balanced.tsv` show joint [support](number.md), conflict,
  insufficient information and disagreement for each claim. `aligned_supports`
  in the paired table requires support for `original_x` and `exchange_y`.
  `all_four` further requires both alternatives to conflict. `all_six`
  additionally requires uncertainty for both withheld controls.
  `original_supported` conditions on support for `original_x`. Joint decisions
  across these interventions combine opinions of **different** agents kept apart
  by assignment.

In paired reading tables, `first_only` and `second_only` count a specific
outcome unique to one method, even if the outcome is a failure. `both` and
`neither` count ties. `identical` counts exact material already included in the
ties. Never add it to the total.
