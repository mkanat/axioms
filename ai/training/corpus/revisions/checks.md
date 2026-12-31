# What did the paragraph comparison find?

The [pairing rule](plan.md) asks how much **visible** writing two paragraphs
share. Checking the resulting matches against those same words would reward the
selection rule. We used separate evidence. One check conceals entire families of
spellings during comparison. Another gives two independent readers just the
paired text and asks about passages and assertions separately.

## Follow a word without using it to find the passage

On a predetermined sample of shared pages, assign a spelling to the concealed
set if the first byte of the SHA-256 of `revisions/mask/` followed by its
case-folded form is divisible by eight. This masks _all_ occurrences of about
one eighth of the spelling families at once, on **both** sides, including
punctuation. Position and length are unchanged. A triple containing even one
concealed member can never help.

For this first check only, ask about a concealed alphabetic word that occurs
once by exact spelling in each article. Pick one per eligible earlier paragraph
by a separate digest of the word. Decide the later paragraph from the visible
material alone. Score whether the word really lies there. A migrated word can
count against a sound match. Conversely a topical term can survive a thorough
rewrite. We measure location agreement on these shared words. Its complement is
not an estimate of the overall pairing error.

### Development

[Direct recomputation](results/dev.audit.tsv) on 7,822 pages recovered all
39,943 retained records and their rival counts before masking. This included
196,962 earlier paragraphs, of which 147,795 had no qualifying triple anywhere
in the later article. With masking, 20,016 matches passed the strict rules. Of
the 34,562 marker questions on 7,252 pages, 14,438 passed those rules.

| Choice of later paragraph                  | Offered | Correct |  Wrong |
| ------------------------------------------ | ------: | ------: | -----: |
| Same paragraph number                      |  25,568 |   8,682 | 16,886 |
| Same relative position                     |  34,562 |   7,133 | 27,429 |
| Most shared, unique visible words          |  34,227 |  33,833 |    394 |
| Most disjoint visible triples in any order |  34,100 |  33,731 |    369 |
| Most disjoint visible triples in order     |  34,100 |  33,728 |    372 |
| In order with minimum count and coverage   |  14,438 |  14,437 |      1 |
| In order with coverage and both margins    |  14,438 |  14,437 |      1 |
| Any order with coverage and both margins   |  14,444 |  14,443 |      1 |
| Neighbor of the strict ordered choice      |  13,765 |       1 | 13,764 |

For relative position map the center of the earlier paragraph number to the same
fraction of the later article, counting paragraphs. For counts take the first
paragraph on ties and abstain at zero. The unordered comparison still requires
the three words _within_ each Collection to appear in the given order and
forbids reusing any position. [The independent checker](controls.py) solves for
the greatest feasible count, including conflicts between overlapping triples.
The neighbor is the following paragraph, or the previous one at the end of a
page.

The main effect was from **minimum count and coverage**. Requiring the margins
changed no answers on this panel. Leaving out the order between triples even
admitted six more correct answers. Thus a very high agreement after screening
does not show that ordering and reciprocity caused it. Counting single
distinctive words was strongest here for the number correct across _all_
questions. The difference in extraction makes paragraph-number comparisons
particularly difficult.

- On the 13,255 questions whose target paragraph differed from the earlier one,
  the strict ordered method issued 2,989 answers and 2,988 were correct. With
  one request per article it gave 3,304 correct in 3,305 attempts out of 7,252
  opportunities.
- In 431 earlier paragraphs, concealed words pointed to more than one later
  paragraph. The best ordered count gave 220 correct and 206 wrong. Only three
  such questions passed the strict check. Some apparent mistakes can describe a
  real split of a passage.
- [All paired counts](results/dev.control.tsv) keep omissions explicit. The
  reference is `ordered_retained`. Columns `only_here` and `only_retained` count
  one-sided successes across all requests. From `kept` onward the columns
  restrict comparisons to requests where the reference answered.

### Training sample

An [independent sample of 5,997 training pages](results/train.audit.tsv)
recovered all 30,306 retained records from 160,042 earlier and 41,234 later
paragraphs. Of [26,568 marker questions](results/train.control.tsv), the strict
ordered choice answered 10,961 and got 10,958 right. The unordered alternative
with the same thresholds added three correct answers. The largest number of
distinct visible words recovered 25,874 positions across the sample, against
25,812 by the largest ordered count without thresholds.

## Ask where in the paragraph

The previous question required survival. The
[second comparison](location-plan.md) uses every concealed alphabetic spelling
seen exactly once in the _earlier_ article. Ask for its later location even if
it disappeared. The writer first assigns the paragraph by the strongest ordered
count without a minimum beyond one. It receives the earlier query position and
may answer **any** later position, with no list of acceptable answers. It writes
every proposal before the checker picks one question per earlier paragraph by
spelling digest.

Of 61,727 development questions, only 34,422 words survived somewhere in the
article. Only 33,608 occurred in the assigned paragraph. Even placing every such
word perfectly would leave many of the original questions unsolved. This check
concerns coordinates within two partially visible texts. Generating new words
from an earlier prompt alone is a different task.

For an earlier question at `p` and a visible origin that moved from `a` to `b`,
use `b + (p − a)`. An origin can be an individual Mass unique in both articles
or the center of a unique triple. If two origins are equally near, the earlier
position wins. Agreement requires proposals from the nearest origin on **both**
sides of the question. An impossible position or missing origin gives no answer.
No answer counts as a miss in the overall comparison.

| Origin or rule                             | Offered |  Exact |  Wrong |
| ------------------------------------------ | ------: | -----: | -----: |
| Same distance from Start                   |  34,513 | 26,455 |  8,058 |
| Same distance from End                     |  34,601 | 27,163 |  7,438 |
| Same relative position                     |  35,095 | 25,301 |  9,794 |
| Nearest individual Mass                    |  34,290 | 32,824 |  1,466 |
| Nearest triple                             |  34,521 | 32,884 |  1,637 |
| Nearest triple, distance reflected         |  33,402 |      1 | 33,401 |
| Column supported by most triples           |  34,393 | 30,605 |  3,788 |
| Nearest triple at least ten positions away |  31,916 | 28,850 |  3,066 |
| Agreement of two individual Masses         |  26,881 | 26,759 |    122 |
| Agreement of two triples                   |  26,398 | 26,280 |    118 |

On the same questions the nearest triple **gained 6,606 and lost 177** exact
positions against Start. The [complete comparison](results/dev.coordinates.tsv)
includes the gains and losses against the nearest word too. The far test
excludes a triple with _any_ member inside the ten-position limit. The paragraph
choice still uses all visible Collections.

A second panel picks only spellings unique in **both** versions. In 3,252 cases
the surviving word changed distance from both boundaries. This diagnostic
deliberately selects failures of Start and End. Relative position recovered 273.
The nearest individual Mass recovered 2,352. Agreement of both sides got 1,546
of 1,564 offers right. A useful change of origin can be very local.
[Repeating this operation](../../revisions/locations/README.md) lets words with
multiple occurrences serve as origins in turn.

## Can the passage remain recognizable while its assertions change?

Two independent model readers received the same [rubric](rubric.md) and numbered
pairs, without source labels, sampling information or access to one another's
votes. Both are instances of the same model. They are neither human judgments
nor independent checks of factual truth. The packet uses 128 distinct
development pages and passages of at most 110 tokens on each side. The
[specified strata](plan.md) deliberately overrepresent borderline matches and
controls. Their pooled proportion is not a corpus estimate.

| Development sample                      | Items | Both called it the same passage | Both called the information the same |
| --------------------------------------- | ----: | ------------------------------: | -----------------------------------: |
| Changed first paragraph                 |    32 |                              30 |                                    6 |
| Changed match                           |    32 |                              32 |                                   12 |
| Changed match near the coverage cutoff  |    24 |                              21 |                                    4 |
| Changed match dated before October 2023 |    16 |                              16 |                                    2 |
| Neighbor of a matched paragraph         |    12 |                               0 |                                    0 |
| Unchanged match                         |    12 |                              12 |                                   12 |

The [first](reader1.txt) and [second](reader2.txt) ballots agree on all 128
passage decisions and on 126 information decisions. The [full tally](review.tsv)
includes partial overlap and the two disagreements. In the changed-match sample,
both readers recognized all 32 passages, yet they judged that 20 gained, lost or
changed information. High overlap of Mass alone did not preserve every
assertion.

Two cases from the early-dated sample illustrate the extraction issue. Item 21
changes the token boundaries around a hyphen in a description of the
[Volvo P1900](https://en.wikipedia.org/w/index.php?oldid=1161920939). Item 70
adds a conversion of a power rating to horsepower in the
[High Grand Falls Power Station](https://en.wikipedia.org/w/index.php?oldid=1152913916)
passage. Both are by English Wikipedia contributors. These are development rows
`1425171 → 16455` and `1152369 → 146325` respectively. The actual earlier
revision identifiers are unavailable. The dates and extracted lines alone cannot
attribute either difference to an edit by a person.
