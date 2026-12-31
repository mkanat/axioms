# Does a longer training match deserve priority?

At position ten in 560,239 screened paragraphs, the primary ordered match in the
prior 16 paragraphs gave 6,263 additional exact recoveries over training alone.
Always preferring a longer training suffix cut that gain to 5,609. Requiring
literal confirmation restored almost all of it, to 6,260. **Confirmation gained
nothing overall over simply using the earlier paragraphs here.** In the
[main study](../README.md), which required a recurring word in the old ending
and tried multiple cuts, the corresponding switch had gained 257.

## Why test the same switch again?

In the [main experiment](../README.md), an earlier paragraph both resembled the
current opening and repeated a word in the next few positions. That second
requirement deliberately favors questions where transferring something might
work. Here we can ask what a decision does on a much wider population, including
all the paragraphs for which earlier text offers no such opportunity.

The [fixed-cut experiment](../breadth/README.md) makes one request after the
tenth visible position of **every** paragraph long enough. A request counts even
if the next position is End. Start with a direct whole continuation from up to
twelve visible positions. When the prompt contains a qualifying alignment, try
three alternatives.

- **Agreement** uses the ending preferred by earlier paragraphs.
- **Length** uses the direct answer when the training alignment is strictly
  longer than the best earlier suffix. Otherwise keep agreement.
- **Confirmation** also requires the direct greedy and whole answers to agree,
  their full path after that longer suffix to occur on two or more training
  pages, and the earlier suggestion to occur on none.

All three keep the same direct answer on inactive requests. An inactive request
contributes zero to every paired difference even when its absolute score is
unknown. Compute the net gain per 10,000 by dividing the difference on active
requests by the full denominator and multiplying by 10,000. The primary outcome
compares the first six positions or an earlier End, retaining punctuation and
ignoring case. The main screen requires the current and all initially competing
paragraphs to be clear of training overlap.

Our [supplementary plan](PLAN.md) was fixed after observing the main development
outcome and the broader coverage. The broader sample uses the same article split
and overlaps with the main sample. Treat it as a change in selection and
coverage within that split.

The primary trigger is an ordered agreement of at least five written positions
covering at least half the longer opening, including three identical final
positions. For comparison we also use only those final three positions, or add
the original recurrence requirement.

## Additional recoveries over a whole training continuation

The first two counts in each row give all measured requests and active requests.
The next three columns give net gains over the whole direct fallback. The last
column expresses the net gain from confirmation per 10,000 requests in that row.
For the contribution of new sequences, the active count includes **only**
ordered matches with new target words in sequence. An exact answer from one
whole training passage cannot supply any of these by construction.

| Requests                           |   Total | Active | Agreement | Length | Confirmation | Confirmed gain per 10,000 |
| ---------------------------------- | ------: | -----: | --------: | -----: | -----------: | ------------------------: |
| Ordered, unscreened                | 614,226 | 48,150 |     6,782 |  6,759 |        7,418 |                   120.770 |
| Last three only                    | 560,239 | 51,959 |     7,024 |  6,351 |        7,192 |                   128.374 |
| Ordered                            | 560,239 | 33,850 |     6,263 |  5,609 |        6,260 |                   111.738 |
| Ordered with recurrence            | 560,239 |  2,037 |       230 |    222 |          256 |                     4.569 |
| Ordered, next token                | 560,239 | 33,850 |     9,859 |  8,922 |        9,787 |                   174.693 |
| Ordered, six text tokens           | 443,233 | 18,485 |     2,384 |  2,176 |        2,413 |                    54.441 |
| Ordered, new sequence contribution | 560,239 |  6,159 |        63 |     55 |           61 |                     1.089 |

On the ordered set, switching with confirmation changed 1,742 answers after
ignoring case. It gained 201 and lost 204. Without the overlap exclusion, it
would instead have gained 636 overall against the local vote. In development,
with the same screen as here, the switch gained 128. Development and unscreened
gains therefore overstated the result on the screened test.

When any three-position match sufficed, the switch did gain, by 168 against the
local vote on 51,959 active requests, about three more recoveries per 10,000
screened cuts. This came from 423 wins and 255 losses, spanning 352 better
articles and 183 worse. Under the original recurrence criterion the switch
gained 26 on 2,037 active requests, with 37 wins and 11 losses. Different
triggers give different answers even when the fallback and the switch are
unchanged.

## Pairs for the primary ordered comparison

For each pair, the net is wins less losses. Better and worse count articles by
total effect. The last two columns give the net remaining after dropping the ten
largest articles or the one with greatest positive effect. The direct whole
fallback is `whole12`.

| Method versus control  | Changed |  Wins | Losses | Better pages | Worse pages | Drop ten | Drop best |
| ---------------------- | ------: | ----: | -----: | -----------: | ----------: | -------: | --------: |
| agreement vs whole12   |  29,464 | 6,905 |    642 |        2,523 |         304 |    5,905 |     6,035 |
| confirmed vs agreement |   1,742 |   201 |    204 |          146 |         140 |        0 |       -11 |
| confirmed vs length    |   6,269 |   776 |    125 |          481 |          95 |      633 |       618 |
| confirmed vs whole12   |  27,722 | 6,701 |    441 |        2,480 |         201 |    5,905 |     6,033 |
| length vs whole12      |  21,453 | 5,925 |    316 |        2,207 |         145 |    5,272 |     5,382 |

For the next position alone the confirmed switch lost 72 against the earlier
vote. For six actual positions before End it gained 29, with 101 wins and 72
losses across 74 better and 50 worse articles. Restrict to the 6,159 ordered
openings with a new word sequence in the target. The switch made 243 changes,
including two lost matches and no gains. Even on the 63 original successes,
lexical novelty contributes only 1.12 additional recoveries per 10,000 screened
requests. Taking a better supported training continuation is a check on familiar
wording.

The switch test used 20,533 distinct literal questions after removing duplicates
across the three triggers. The switching procedure and comparison were fixed
before seeing test outcomes. We ran the switch calculation after the broader
study had scored its baseline forecasts. Only the opening, the earlier rows and
training observations enter the switching decision.

## Independent checks and reproduction

A [separate reader](forward.cpp) scans every training paragraph in its original
order. It uses one internal triple for efficient lookup, checks the full path
and never crosses a paragraph boundary. The main
[literal reader](../observe.cpp) starts from the reverse position index. We
required identical witness files from the two searches on every literal support
question in the main study, including the specific article, paragraph and
position of the first two qualifying articles when available.

The [cross-check](compare.py) also compares the fixed-cut activations, paired
wins, losses, changed proposals, article effects and gain identities on all 15
combinations of trigger and panel, separately for development and test. One
sensitivity calculation intentionally differs. Here the ten largest articles are
counted by total eligible cuts in each panel. The original broader check counts
them by active cuts.

Run after the [main calculation](../REPRODUCE.md) and
[fixed-cut controls](../breadth/README.md). The first scan below is already
included in the main instructions.

```sh
sha256sum --check ai/training/parallel/articles/recheck/freeze.sha256
base=ai.training.parallel.articles.recheck
for split in dev test
do
  python3 -m "$base.scan" --split "$split"
  python3 -m "$base.broader" --split "$split"
  python3 -m "$base.broader" --split "$split" --score
  python3 -m "$base.compare" --split "$split"
done
```

See the confirmation tables for [development](../results/dev.confirmation.tsv)
and [test](../results/test.confirmation.tsv). In their `novel_matched` panel the
denominator includes matched, screened requests with new author sequences. The
[development](../results/dev.novel-rate.tsv) and
[test](../results/test.novel-rate.tsv) contribution tables use **all screened
fixed cuts** as the denominator. Only the former subset needed a lexical search
to measure the difference. Unchanged answers contribute zero.

After running both splits compare the [recorded hashes](output.sha256) with
`sha256sum --check ai/training/parallel/articles/recheck/output.sha256`.
