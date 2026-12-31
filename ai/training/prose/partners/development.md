# Development evidence

The [2026 training text](../../corpus/links/README.md) contained 3,391,170,214
positions, excluding boundaries. We observed 1,125,636,957 spelling and article
combinations eligible for positional comparisons. The article samples retain
36,477,452 observations. The separate table of **every** immediate follower of a
rare alphabetic word contains 166,190,145 entries.

Of [34,488,176 development openings](results/dev.coverage.tsv), 1,658,111 ended
in a qualifying rare word. The final pair was absent from training in 271,427
cases. At 133,716 of them the preceding ending had length at least three with
three supporting articles. The limit of 256 sites left **105,166 openings on
30,627 articles**, about 0.305% of all openings. The literal ending on those
cuts is exactly one word. Every writing decision below sees only prior positions
in that paragraph and the unlabelled training text.

## What would a writer gain?

The [original ledgers](results/dev.issued.tsv) and
[later comparisons](results/dev.agreement.tsv) keep the same literal answer
outside their scope and whenever the first choice would remain unchanged. The
first position can be End. Later exact runs require the indicated number of
ordinary positions. Alphabetic counts use the author's spelling.

| Writing method                                           | First / 105,166 | Alphabetic / 74,101 | Two / 102,615 | Three / 100,673 | Six / 96,608 |
| -------------------------------------------------------- | --------------: | ------------------: | ------------: | --------------: | -----------: |
| Literal last word                                        |          16,633 |               8,052 |         3,114 |             881 |          118 |
| Vote after any substitution, without a support threshold |          13,489 |               5,256 |         2,817 |           1,256 |          454 |
| Count familiar pairs of occurrences                      |          18,763 |               7,789 |         3,259 |           1,149 |          320 |
| Also require repeated alignment                          |          18,595 |               8,690 |         3,489 |           1,176 |          275 |
| Force a new follower with both alignments where possible |          11,781 |               5,653 |         2,344 |             748 |          126 |
| Agreement without the partner stage                      |          20,424 |               9,311 |         4,236 |           1,570 |          446 |
| **Selected agreement rule**                              |      **20,670** |           **9,465** |     **4,315** |       **1,605** |      **459** |
| Same rule, only issue new pairs                          |          17,636 |               8,514 |         3,611 |           1,203 |          253 |

The [selected writer](agreement.md) changed 20,604 openings. It
[gained 6,249 and lost 2,212](results/dev.agreement-pairs.tsv) first positions
compared with the literal answer. Net improvements occurred on 4,663 articles,
losses on 1,588. There were 103,236 eligible openings whose paragraphs had no
complete or 32-position match in training. On those openings the first counts
were 20,180 against 16,324 and the six counts were 386 against 111. Recurring
shorter wording remains a substantial source of evidence.

The main question concerns unobserved placements. At 36,467 eligible openings
the author's own next position had never followed the last visible word in
training. Agreement **proposed** a new placement on 3,085 cuts. It recovered
1,294 first positions, including 598 alphabetic ones, and lost 291 correct
literal decisions. This gives
[1,222 distinct new pairs](results/dev.agreement-types.tsv) recovered on 1,143
articles. The high rate on offers is conditional on choosing to offer. Most of
the author's new placements remain unrecovered.

## How much depended on the partner?

The first stage alone supplied 1,031 of those new recoveries. The second stage
supplied 263 more from 831 additional offers. Of those 263, only **31** would
escape a plain vote after any substitution if that vote could act on a
plurality. On the 167 new offers where these decisions disagreed, the plain vote
recovered 22 and the literal writer 20. Much of the advantage came from deciding
when a proposal had adequate support.

Keeping stages one and three fixed, the true second stage gained 367 and lost
121 first positions compared with omitting it. Against rotation of the right
observations it gained 283 and lost 246. Against the same count of donor sites
chosen by similarity of total spelling frequency it gained 232 and lost 256.
This last comparison warns against attributing all improvements to the positions
shared by the actual partners.

The [matched-origin control](matched.md) could draw another spelling with the
required observations at [103,348 cuts](results/dev.matched-coverage.tsv). The
following [first-position counts](results/dev.matched.tsv) give both arms the
**same** fallback if they cannot answer. Each row has its own population and
fallback.

| Comparison                                             |    Cuts | Actual observations | Other spelling | Common fallback |
| ------------------------------------------------------ | ------: | ------------------: | -------------: | --------------: |
| Simple two-sided vote                                  | 101,269 |              12,947 |         11,959 |          12,758 |
| Two-sided with equal positive donor counts             |  12,372 |               1,522 |          1,454 |           1,447 |
| Repeated two-sided vote                                | 101,269 |              12,652 |         11,657 |          12,758 |
| Only alphabetic followers unseen after either spelling |  94,292 |               1,629 |          1,539 |           1,661 |
| Selected agreement procedure                           | 103,348 |              20,304 |         20,206 |          20,063 |

The actual observations gained 988 first positions over the alternative in the
first row. The next two alternative spellings gave net differences of 1,047 and
929 on their respective populations. In the last row the corresponding
differences were 98, 113 and 92. Forcing a new alphabetic placement, the actual
observations beat the alternative by 90 first positions and 21 whole sixes,
while the entire eligible pool recovered 32 more first positions than the actual
observations. Exchanging the origin changes several aspects of observed use at
once. This comparison isolates the identity of the observations much better than
it isolates a particular Meaning.

## What happened to the initial hypotheses?

- Across the full common pool of 103,069 openings, the two-sided ballot
  recovered 13,164 first positions against 12,822 after rotating right halves of
  the observations. The repeated ballot gave 12,863 against 12,492. Both sides
  fell back to the eligible pool. With paired counts for familiar placements,
  [the rotation comparison](results/dev.symmetric.tsv) gave 14,267 against
  14,321 on 78,860 cuts.
- On the 45,022 cuts where both familiar-placement ballots could act, the
  [repeated alignment](results/dev.pairs.tsv) got 9,743 first positions against
  10,091 without it. It gained 150 alphabetic first positions net on this common
  population. The larger gain of 901 in the ledger table includes returning to
  the literal writer where the alignment is absent. Even and odd donors gave net
  losses of 215 and 234 first positions on their separate common populations.
  Counting just the first cut per
  [distinct final spelling](results/dev.reuse.tsv) retained a loss of 316.
- Requiring both alignments for a new placement yielded
  [413 correct first positions](results/dev.novel-types.tsv) on 34,412
  proposals. On those **same openings**, removing the second alignment gave 519.
  Requiring enough observations to ask both questions but neither alignment
  gave 547. Taking as many eligible sites per half as the second alignment
  allowed, favoring the commonest proposed words, gave 523. The additional
  agreement lost 54 and 66 first positions on the separate article halves. Of
  the 413 recoveries, 401 could also be justified with
  [ten separate articles](results/dev.independent.tsv). Separate evidence can
  exist for a decision that still fails a comparison against a simpler rule.
- On [39,936 ties](results/dev.ties.tsv) in the eligible pool, the best repeated
  alignment recovered 2,277 first positions against 1,847 using the earliest
  occurrence. Taking the commonest proposed word throughout training recovered
  3,356.
- Increasing the observation cap from 8 to 32 per half improved familiar
  repeated votes from 2,655 to 2,872 first matches on 8,565 cuts where both
  could act. The [additional 36,457 cuts](results/dev.growth.tsv) gained 1,050
  first matches net against the literal writer. The selected rule recovered
  [20,604 firsts at 8](results/dev.agreement.8.tsv),
  [20,692 at 16](results/dev.agreement.16.tsv) and 20,670 at 32. Additional
  observed positions can change support more than precision.
- With the literal ending already two positions long, counting familiar pairs
  lost 6,235 first positions against the literal writer on 229,720 cuts. Also
  requiring repeated alignment lost 972 on 146,255 cuts. This check cautions
  against applying the transfer wherever the earlier Collection happens to have
  donors.

## How often was a genuinely new six right?

The [first-word exchange](results/dev.swaps.tsv) produced 31,276 unseen sixes
and recovered four. Simply placing the literal first choice before the same
remaining tail recovered five unseen sixes. The more demanding
[construction](construction.md) held the first choice fixed. On 85,242 two-sided
ballots, letting a donor rejoin on the last choice generated 5,375 new sixes
with zero exact matches. Total exact sixes went from 420 to 421. The joint vote
with the true signed distances recovered 2,704 pairs against 2,640 shifted, with
398 exact sixes against 399. The early switch of source recovered
[one of 26,203 new sixes](results/dev.rejoin.tsv), while
[losing 154 originally correct sixes and gaining five](results/dev.rejoin-pairs.tsv).
See the [specific example](examples.md#a-six-that-had-never-appeared).
