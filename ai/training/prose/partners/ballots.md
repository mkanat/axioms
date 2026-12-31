# What qualifies a donor?

See [the experiment](plan.md) for the meaning of `P x`, `P y f g` and `x z`. The
[comparisons](compare.hpp) always start with the same earlier training sites. A
rule can keep a subset or select the sites with the greatest positive amount of
evidence. Each retained occurrence then gets one vote, except for the explicit
counting of pairs of occurrences. If no site qualifies the rule abstains. The
[writer](write.cpp) holds no reference text.

For one candidate `y`, let `a` range over observations of `x` and `b` over
observations of `y`. Both samples come from the article half opposite the donor
and exclude occurrences after `u`. Let `L` be how many of positions −1 and −2
agree in one pair `(a, b)`, and `R` the corresponding count at +1 and +2.
Positions are always relative to the observed occurrence of the central
spelling. A boundary can agree at its own position. Nothing agrees past a
boundary.

## The first change of origin

| Ballot                        | Criterion                                                                                                                                                     |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `any`                         | Any real `y`, including punctuation. This is the only ballot without the following pool requirement.                                                          |
| `pool`                        | At least two article observations for each of `x` and `y` in the evidence half. All samples require alphabetic words with at least four training occurrences. |
| `signed`                      | Largest mean of `L + R` over all pairs.                                                                                                                       |
| `shared`                      | Largest number of distinct common pairs of a Mass and a signed distance.                                                                                      |
| `moving`                      | Some alphabetic Mass has at least two different signed distances in common.                                                                                   |
| `joint`                       | Some pair agrees at two or more positions in total.                                                                                                           |
| `across`                      | Some pair agrees on both sides, so `L × R` is positive.                                                                                                       |
| `near`                        | Some pair agrees at both −1 and +1.                                                                                                                           |
| `left`, `right`               | Some pair agrees at both distances on the indicated side.                                                                                                     |
| `letters`                     | As in `across`, requiring an alphabetic agreement on each side.                                                                                               |
| `raw`, `top`                  | Largest sum or mean of `L × R` over observation pairs.                                                                                                        |
| `repeated`                    | Two `across` pairs using different rows of each spelling.                                                                                                     |
| `mirror`, `twice_mirror`      | Reflect `y` about its origin, including swapping Start and End. Then apply `across` or `repeated`.                                                            |
| `split`, `twice_split`        | Combine the left side of each `y` row with the right side of the next, wrapping around. Then apply `across` or `repeated`.                                    |
| `hide`, `twice_hide`          | Exclude all pairs with `f` at +1 in either row. Then apply `across` or `repeated`.                                                                            |
| `amount`                      | Highest ratio of the smaller total spelling count to the larger, for `x` and `y`.                                                                             |
| `first_k`, `amount_k`         | Same donor count per half as `across`, using earliest sites or the highest ratios from `amount`.                                                              |
| `first_twice`, `amount_twice` | Same two count controls for `repeated`.                                                                                                                       |

The repeated comparison can be checked without choosing an order in which to
pair rows. At least two different rows of each spelling must participate. If a
first matching pair has no disjoint match, every other match shares one of its
two rows. Having two observations on each side then requires a match sharing
only the first member and one sharing only the second. Those two matches are
disjoint.

## The continuation

| Ballot                            | Criterion                                                                                                         |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `known`, `new`                    | At least one direct observation of `x f` anywhere in training, or none.                                           |
| `popular`                         | Most direct observations of `x f`.                                                                                |
| `role_known`, `repeated_known`    | Both `known` and the indicated first alignment, `across` or `repeated`.                                           |
| `new_across`, `new_repeated`      | Both `new` and the indicated alignment.                                                                           |
| `preferred`, `preferred_repeated` | On endings of width one, a tied or unique top count for `f` after `x`. The second rule also requires `repeated`.  |
| `product`, `product_repeated`     | Same sites as `known` or `repeated_known`, counting one vote for each pair with a direct occurrence of `x f`.     |
| `second`, `reverse_second`        | Offered `g` at +2 or −2 in some observation of `x`. Requires a real `f`.                                          |
| `second_other`                    | Agreement at +2 plus an `across` match using a row of `x` without that agreement, hiding `f` at +1 in either row. |
| `new_second`                      | Both `new` and `second`.                                                                                          |

The product-weighted controls keep this vote count per known site and substitute
`twice_mirror`, `twice_split` or `twice_hide` for the ordinary repeated
alignment. They appear as `product_mirror`, `product_split` and `product_hide`.
The controls `product_first` and `product_amount` instead match the count of
retained known sites per article half, selecting among known sites by source
order or by the ratio used in `amount`.

## The second change of origin

In each case require `new`. A candidate `z` must actually follow some sampled
`x`. Use samples of `z` and `f` from the same evidence half, excluding rows
where either word immediately follows `x` or `y`. These two samples test another
proposed alignment.

| Ballot                      | Criterion                                                                                                                                 |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `admitted`                  | Two usable rows each of `f` and some such `z`.                                                                                            |
| `follow`, `follow_mirror`   | Some such `z` has a repeated alignment with `f`, or would have it after reflecting `z`.                                                   |
| `admitted_twice`            | Both `admitted` and a repeated alignment of `x` and `y`.                                                                                  |
| `reciprocal`                | Both `admitted_twice` and `follow`, aligning both pairs.                                                                                  |
| `reciprocal_mirror`         | Both `admitted_twice` and `follow_mirror`.                                                                                                |
| `pair_first`, `pair_common` | Same number of donors per half as `reciprocal`. Take the earliest `admitted_twice` sites or those with the most frequent `f` in training. |

The prefixes `even_` and `odd_` on selected rules restrict the donors to that
article half. The other half still supplies observations for both alignments.

In the [swap](exchange.py), keep the single winning `y f g ...` continuation of
`reciprocal`. Choose an alternative `z` by the greatest observed count of `x z`.
`available` uses all eligible `z` for that donor and `aligned` only those
passing the repeated second comparison. `first_k` uses the same number of
distinct alternatives as `aligned` in order of first sampled occurrence.
`mirror` uses the reflected test. `next` requires `g` at +1 somewhere in the
other rows of `z`. `both` combines `next` with `aligned`. `hidden` checks
alignment again excluding all rows of `f` or `z` with `g` at +1. `splice` simply
replaces the first word with the literal writer's first choice, respecting an
immediate End.
