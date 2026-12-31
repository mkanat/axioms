# Can we write the opposite order without initials?

The [earlier search](../README.md) found a relationship between two observed
orders and a shared reference. The
[initials experiment](../../initials/realign/transfer/README.md) used the
letters of abbreviations to recover names in the opposite order. After seeing
both results we designed this additional experiment. We already know the 2026
development and test results in the preceding study. We will evaluate on
additional pages, freezing this procedure, code and answers before examining
those paragraphs for this study.

## Use 2023 training articles alone

Use the same [Masses and arrangement](../protocol.md). For each spelling X,
identify the eligible Y preceding `( X )` in the largest number of distinct
articles. Require a unique positive winner. This is the earlier strict lookup
from the second spelling to the first. It excludes common words and three-letter
runs, exact initials even across case and spellings under four letters.

Given just `X (`, write **Y and the closing mark**. Never inspect the next
token, presence of a closer or earlier words on the page to select a reply.

- The primary test (`ordinary`) requires every word of X and Y to be lowercase
  or title case, excluding internal capitals and capital strings. Require
  **zero** previous occurrences of `X ( Y )` anywhere in training, even ignoring
  case and even when X is the end of a longer name.
- Also show all 94,740 offers, the 86,183 absent in exact case, the 85,103
  absent after folding case and their breakdown by capitalization. The primary
  set contains 79,683 offers.
- Within the primary set, separate lowercase pairs, different first letters, no
  shared runs of two letters, no shared letters, single-word and longer replies.
  Check matches when neither a more frequent Y for X nor a more frequent X for Y
  exists in the original order, requiring unique winners both ways. Check two or
  five supporting articles. Separate zero, one or multiple appearances of `X (`
  anywhere, including as a suffix.

## Controls

Literal gives the first **two** positions most frequently observed after `X (`
on distinct pages. Take X as the longest inventory entry before the mark.
Include all possible continuations. Score paragraph End once. On ties choose the
pair with the lowest token numbers in training order, with End first. Abstain
when no opening exists. Also show the subset with a unique literal winner, cases
where the exchanged order has more supporting articles than the best literal
pair, and openings unseen with X as the longest spelling.

For a second control, exchange replies within groups of spelling pairs with no
folded occurrences in the proposed order. Match X and Y separately on number of
words, first-letter capitalization, ordinary case as defined above and powers of
two in the page counts. Also match the number of previous openings in the three
bands above and articles supporting the exchange in bands of one, two or at
least three. Shuffle in inventory order with seed 41 and take adjacent pairs.
Require four distinct spellings and the strict letter rule in both new
assignments. A control reply may have occurred directly in training, giving it
an additional opportunity. Report these matched cases on their own denominator.

## Score additional articles

From the [2026 paragraphs](../../corpus/links/README.md) assigned to the train
partition, take only articles whose numeric IDs are absent from **all three**
retained [2023 splits](../../corpus/articles/README.md). These are additional
articles in the retained material. We do not know that they were newly written.
The 2026 training partition has supplied other studies in this repository. Here
it serves only to check frozen proposals. No link data enter this experiment.

Use the [index](../../corpus/links/index/README.md) to locate every opening mark
on these pages and read its original paragraph. Collapse repeated paragraphs
ignoring case. Remove matches to the 2023 training text and the 2026 development
and test paragraphs. Use 128 bits of SHA-256 of each folded line as the
duplicate check. The comparison file contains lines with the mark preceded by a
space, which covers all eligible openings.

Take X as the longest inventory spelling immediately before the mark. Report all
attempts and the first occurrence of each X in corpus order. Compare first
positions, first pairs and complete replies. Report pair gains and losses
against Literal and the complete successes and number of distinct spellings and
articles supplying them. Also show cases with no earlier Y in the paragraph
before X, ignoring case. Count how often the author's actual words and closer
formed a strict ordinary eligible reply, without requiring that the reply was
new. This is an opportunity count.

For every successful new exchange verify the held-out paragraph, original
opposite order and absence from the separate folded training indices. Treat the
repeated overlapping comparisons as descriptive.
