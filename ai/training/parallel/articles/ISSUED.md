# How often does a method propose something new?

The [main plan](PLAN.md) checks novelty by first looking at the author's words.
That gives a denominator for how many unfamiliar targets were recovered. It does
not tell us how many unfamiliar suggestions were wrong.

This **supplementary** check was added after freezing the main comparisons and
seeing the development results. It changes no opening, proposal or main score.
[The calculation](issued.py) starts with the recorded suggestions on the
screened subset and includes every miss. It deliberately checks a smaller set of
representative procedures.

Use the same [normalization and training scan](words/README.md) and require at
least two alphabetic tokens in a suggestion. Count it as new only if the entire
normalized sequence is missing from every training paragraph, every earlier
paragraph of this article and the visible prefix. Score successful recovery on
the full original token sequence, including punctuation, numbers and any End,
after case folding. One column counts all new proposals and another counts only
the correct ones. Check that the latter agrees exactly with the independently
computed count based on new author targets.

A whole continuation taken directly from a training paragraph must have zero new
proposals. An unchanged copy from an earlier paragraph must also have zero.
Greedy realignment can break that constraint since successive positions can come
from different passages.

Here, novelty is an absence check on consecutive words inside paragraphs.
Multiple variants of familiar material can pass. The judgment says nothing about
new ideas, factual accuracy or whether other completions were possible.

## What the methods actually wrote

Test results use all 26,900 screened openings. Each procedure supplied one entry
per opening, including empty direct answers. The last three methods generate the
entire remainder through End. The others predict six positions or End. `whole12`
means an observed path of up to six positions from an initial suffix of up to
twelve. See [all method names](REPRODUCE.md#method-columns).

Multiword counts outputs with at least two alphabetic tokens. New suggestions
counts the subset absent as a word sequence from both sources. Distinct new
counts the different normalized sequences in that subset. Exactly right counts
all occurrences of exact recoveries among the new suggestions, followed by the
number of different articles with at least one. The final column divides exact
recoveries by new suggestions, counting repeated outputs each time.

| Method       | Multiword | New suggestions | Distinct new | Exactly right | On pages | Exact share of new |
| ------------ | --------: | --------------: | -----------: | ------------: | -------: | -----------------: |
| copy         |    25,228 |               0 |            0 |             0 |        0 |                n/a |
| reuse        |    25,245 |           6,745 |        6,070 |           636 |      124 |              9.43% |
| single       |    24,103 |           4,885 |        4,614 |           594 |      118 |             12.16% |
| agreement    |    23,885 |           4,763 |        4,514 |           611 |      122 |             12.83% |
| two          |    23,885 |           4,711 |        4,469 |           611 |      123 |             12.97% |
| whole12      |    18,921 |               0 |            0 |             0 |        0 |                n/a |
| greedy12     |    21,535 |           1,022 |          758 |             0 |        0 |              0.00% |
| confirmed    |    23,427 |           4,238 |        4,011 |           588 |      119 |             13.87% |
| together     |    23,427 |           4,207 |        3,985 |           588 |      120 |             13.98% |
| origin_moved |    25,696 |           8,927 |        7,265 |           396 |       63 |              4.44% |
| vote_copy    |    24,465 |               0 |            0 |             0 |        0 |                n/a |
| vote_both    |    24,509 |           7,108 |        6,076 |           384 |       64 |              5.40% |

The extra training checks in `together` reduced the number of new suggestions
relative to agreement by 556. They recovered 23 fewer new author targets even
though the exact fraction of new suggestions rose from 12.83% to 13.98%. These
fractions use different denominators. A procedure can raise its fraction by
making fewer risky proposals.

At the other extreme, direct greedy realignment with an extended suffix issued
1,022 new suggestions without recovering any such author sequence. Taking a
whole direct answer could only reuse an existing sequence. Full paragraph
transfer with `vote_both` repeated a different tradeoff. It recovered 12 fewer
new endings than `origin_moved` while issuing 1,819 fewer new suggestions.

The test audit checked 65,789 different suggested word sequences, including the
known ones, with 30,514 training hits re-read in 24,813 paragraphs. See
[counts on both splits](results/issued.tsv) for separate training and
visible-text absences. Case, repeated openings and alternative acceptable
answers can all affect interpretation. An exact match is only one way a proposal
can be useful.

The [follow-up on components](results/COMPONENTS.md) also counts new proposals
for the additional interval controls. The rule with the largest number of
correct new sequences issued more such proposals than whole-interval transfer
and matched the author on a smaller fraction of them.
