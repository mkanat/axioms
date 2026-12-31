# Do two supporting articles make a difference?

A high positional match can come from a lone example. It can also be the best
agreement on many pages. The [development investigation](../size/README.md)
suggested that these have different implications for predicting a change. We
specified a [separate replication](plan.md) before opening the test split. It
uses the full training inventory and the original writer's decisions. All the
steps that suggested this comparison took place on development questions.

## What prompted the comparison?

On the [development split](dev.txt), the two rules disagreed 7,186 times. The
ranked choice preferred stronger positional matches. The common choice preferred
more articles with the same exchange. In 4,993 disagreements the winning best
example matched only one or two of the four words in place.

| Evidence for the ranked choice at one or two matches                  | Ranked only correct | Common only correct | Neither |
| --------------------------------------------------------------------- | ------------------: | ------------------: | ------: |
| One best article                                                      |                 349 |                 422 |   1,897 |
| Multiple best articles                                                |                 776 |                 269 |   1,280 |
| One best article, both alternatives observed on at least two articles |                 280 |                 249 |   1,050 |
| One best article, also match total exposure within twofold            |                 127 |                  70 |     357 |
| Multiple best articles, same twofold check                            |                 381 |                 136 |     620 |

The first row can look as though one good witness is a bad reason to change the
answer. The third row complicates that interpretation. Subtracting it from the
first leaves 69 gains and 173 losses in cases where the ranked choice had **only
one supporting page in total**. Both the number of articles at a specific
position and the total opportunity to see the exchange matter in this
comparison.

We also held the original expression, both alternatives, and the number of
matches fixed. We found 144 pairs of prompts, on separate development articles,
where the winning match occurred on one training article for one prompt and on
several for the other. Comparing the signed change in success, multiple articles
did better in 46, the two tied in 72 and one article did better in 26. Taking
one pair per original expression gave 22, 39 and 20. These small counts limit
the strength of a conclusion about the role of repetition alone.

The secondary comparison retains common in the first row above and ranked
everywhere else. It gave 10,458 exact replacements on 25,324 development
prompts, versus 10,385 for ranked and 10,419 for the two immediate neighbors
alone. With the strict spelling screen it gave 2,224 versus 2,249 and 2,262. We
include these cases because the decision was suggested by the observed
development outcomes.

## Reading the tables

- The first table compares ranked against common on disagreements. Group `all`
  includes each disagreement once in the row with both other labels set to
  `all`. `matches` counts simultaneous words in place in one earlier exchange
  for the ranked choice. `articles` counts articles achieving that maximum. Two
  or more such pages can exhibit identical or varied four-word exteriors.
  `repeatable` and `balanced` require at least two articles overall for both
  alternatives. The latter additionally matches total counts within twofold.
- The second table compares retaining the common choice in the specified cases
  against each original control on **all** prompts. Every rule has equal
  coverage. Both tables report gains, losses and neither correct on changed
  answers. The last two columns give the net gain after excluding up to ten
  source terms with the largest positive or negative contributions.
- The last table compares matched contexts. L means ranked lost, N means neither
  answered correctly and W means ranked won. In `LW` the one-article case is L
  and the multiple-article case W. Up and down compare the multiple-article case
  to the one-article case. The final net sums differences with W worth +1, N
  worth zero and L worth −1. The `unique` draw disallows reuse of the source
  term.

## Reproduce

Run after the [original writing decisions](../reproduce.md) from the repository
root. The programs use the signed observations and the exact exchanges. The
nested [size experiments](../size/README.md) need not be rerun. Repeat for each
released split, changing `s` from `dev` to `test`.

```sh
m=ai.training.revisions.meaning.witnesses
d=ai/training/revisions/meaning/witnesses
q=tmp/symbols/revisions/meaning/witnesses
s=dev
python3 -m unittest "$m.test_witnesses"
python3 -m "$m.record" "$s"
python3 -m "$m.pairs" "$s"
```

The [protocol manifest](before.sha256) links the original study with the
programs for this follow-up and the
[development predictions](development.sha256). Only after recording decisions
and matched pairs should the scorer use the original targets. The separate audit
also needs the original writing table.

```sh
sha256sum --quiet -c "$d/before.sha256"
sha256sum --quiet -c "$d/development.sha256"
python3 -m ai.training.revisions.meaning.review "$s"
python3 -m "$m.score" "$s"
python3 -m "$m.audit" "$s"
diff "$q/$s.txt" "$d/$s.txt"
```
