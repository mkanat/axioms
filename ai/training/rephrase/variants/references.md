# A check with the old training text and new labels

Use five partitions of [Tatoeba training](../../corpus/tatoeba.md). Learn
exchanges from the English text of four partitions for use in the fifth. Omit
whole connected components, including exact duplicates under punctuation and
case normalization. The five omitted sets contained 321,988, 323,147, 344,939,
321,935 and 323,621 English rows. We saved all choices and edits, with digests,
before reading the links inside these partitions.

The original study had observed these texts together as unlinked training
evidence. The group split itself used the links. The new calculations relearned
everything, including capitalization, on the smaller inventories. This permits a
fresh comparison against reference labels in this study, with some earlier
exposure to the language and the editing patterns.

## Did the writer reproduce the alternative?

Keep [the planned](plan.md) exact single-word differences. Count each direction
separately. The replacement must be right, including the position in the open
comparison. Give an abstention zero. Compare direct English links with indirect
links sharing translations in at least two languages and having no direct link.

| Rule                      | Direct, given site | Direct, open | Indirect, given site | Indirect, open |
| ------------------------- | -----------------: | -----------: | -------------------: | -------------: |
| Directions                |              6,474 |        6,474 |               32,762 |         32,762 |
| Shared count              |              3,874 |          736 |               15,087 |          6,716 |
| Coverage                  |              3,836 |        3,114 |               14,912 |          9,803 |
| Parallel                  |              3,831 |        2,857 |               14,426 |          8,769 |
| Bounded                   |              3,842 |        2,959 |               14,792 |          9,377 |
| Apart                     |              3,781 |        3,217 |               13,500 |          8,257 |
| Both                      |              3,820 |        3,175 |               13,633 |          8,350 |
| Rotate the extra evidence |           3,595.86 |              |            12,768.48 |                |

A usable exchange for the reference words existed in 5,112 direct and 23,810
indirect directions. At the given site, coverage and parallel made different
choices on 291 direct directions. Parallel gained 72 and lost 77. It recovered
14 changes of `father` to `dad` and four of `permitted` to `allowed`, while
losing 13 changes of `scared` to `afraid`. On 3,172 indirect disagreements it
gained 647 and lost 1,133. Shifting the supplemental evidence to different
candidates of each word did worse. These extra positional observations help
relative to misplaced evidence. They gave little basis for preferring addition
to leaving the scores alone.

In the indirect comparison, losing `this` to `that` and `his` to `her` accounted
for 656 of the 1,999 losses from using Apart at the given site. A translation
can conceal distinctions readers of the original would care about. Also, a
reference can be good while some other change works equally well.

## Where does the difference arise?

As a diagnostic **after** the scores above, hold the location chosen by one rule
fixed. Apply a second rule to choose a word there. This needs no new training.
When the position misses the reference, no replacement can succeed.

| Location by | Correct location, direct | Word by coverage | Word by parallel | Word by apart | Word by both |
| ----------- | -----------------------: | ---------------: | ---------------: | ------------: | -----------: |
| Coverage    |                    3,849 |            3,114 |            3,095 |         3,114 |        3,136 |
| Parallel    |                    3,591 |            2,866 |            2,857 |         2,866 |        2,898 |
| Apart       |                    3,952 |            3,230 |            3,215 |         3,217 |        3,242 |
| Both        |                    3,893 |            3,158 |            3,146 |         3,148 |        3,175 |

Changing only the word from coverage to parallel loses 19 direct matches, then
changing the location loses another 238. Adding bounded support to Apart for the
word gains 25, then moving the location loses 67. On indirect links the latter
changes gain 67 and 26 respectively, still below the 9,803 matches for coverage.
We took these distinctions to [another blind reading](placement.md).

## How much comes from repetition?

Weight each unordered word exchange equally, averaging within it first. The
direct panel has 1,074 such exchanges in 2,743 connected components. The
indirect panel has 4,670 in 10,292 components.

| Rule     | Direct given site | Direct open | Indirect given site | Indirect open |
| -------- | ----------------: | ----------: | ------------------: | ------------: |
| Count    |            21.24% |       3.44% |              11.06% |         1.76% |
| Coverage |            21.16% |      12.43% |              11.03% |         5.55% |
| Parallel |            21.15% |      11.62% |              11.16% |         5.43% |
| Bounded  |            21.32% |      12.25% |              11.07% |         5.54% |
| Apart    |            20.30% |      13.63% |              10.82% |         6.21% |
| Both     |            20.56% |      13.84% |              10.92% |         6.30% |

Direct given-site coverage and parallel get 602 and 595 on the 1,452 directions
with different known contributors. Remove just the largest component (1276) from
the entire direct panel and their ordering reverses by three matches, 3,741 and
3,744 out of 6,110. On the 13,772 indirect directions with different known
contributors, coverage and parallel get 5,672 and 5,478. The
[full check](check.py) also reports equal weighting by component. The many
directions, word pairs, authors and groups overlap.

The English material and links come from
[Tatoeba contributors](https://tatoeba.org/en/downloads) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).
