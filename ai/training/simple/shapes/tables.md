# Reading the counts

The [protocol](protocol.md) defines the decisions in each comparison. The
[reproduction guide](reproduce.md) explains where to find the complete set of
counts. The smaller tables linked here have UTF-8 tab-separated columns, one
header row and no article passages. Counts are numbers of **requests** or pages,
including repeated occurrences of the same pattern across pages.

## Which questions went in?

Use `part` and `order` together. `calibrate` and `dev` were used for design.
`reserve` and `test` are the two evaluation partitions with matching article
titles. The `different/` prefix means the two titles differed. `prompts` is the
independent authored collection.

- In `main`, a split goes from one ordinary English unit to two Simple units. A
  join goes the other way. In `mirror`, exchange the publications. The same page
  can occur in both orders.
- The authored pairs use `main` only. For exact comparisons both directions of
  each pair were tried. The blind reading uses one direction per pair.
- [Population](results/population.tsv) records the groups under study. `local`
  gives `issued_split`, `issued_join` and `issued_both` for the three
  denominators and `aligned` for the questions with an observable unique local
  exchange. `family` records movement of a Collection. `echo` records repetition
  of an earlier occupant. `composition` records the two applied together. A
  group with no instances can be absent.
- Read subsets separately. For example, `complete` and `partial` partition
  `aligned`. Several screens for novelty overlap. `separated` is a subset of
  both `diffuse` and `unseen_both`. The [screen definitions](protocol.md)
  specify which material was excluded.

## Decisions on the whole request

[Local outcomes](results/local.tsv) contain one row per partition, publication
order, task, group and method. `all` uses all requests, counting an absent
reference as a missed match. The location and wording comparisons require a
unique alignment, even when included in the larger denominator.

| Column             | What gets counted                                                                                                               |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| `total`, `acted`   | All requests, and requests with a proposal                                                                                      |
| `site`, `insert`   | Exact endpoints, and exact replacement words regardless of endpoints                                                            |
| `exact`            | The same proposal matched both endpoints and words                                                                              |
| `rendered`         | Application gave the same text as the reference **local** change                                                                |
| `whole`, `first`   | Full requested passage, and agreement through its first ending                                                                  |
| `seen`, `copied`   | Entire output previously observed as a unit or pair, and entire output occurring continuously in the source with its final mark |
| `added`, `dropped` | At least one uncommon spelling added or lost                                                                                    |
| `number`           | Multiplicity of at least one token containing a decimal digit changed                                                           |

Abstaining leaves the source unchanged. It can still count for `copied` and
`first`. In task `both` the first eight count columns require the event in both
directions on the same page. Each of the last five fields flags either
direction. For `both` with group `all`, use only subjects eligible on both
sides.

`across` allows the best evidence on its two sides to come from different
observations. `joint` prefers both sides together. `prior` and `later` use just
one side. `fixed` keeps Joint's interval and ignores its surroundings when
filling it. `middle` inserts or removes only a mark. `mark` replaces Joint's
entire chosen interval with the mark or nothing. `site_mark` preserves the
surrounding words including the chosen interval's other tokens. `conserve` uses
complete training observations and preserves the counts of uncommon words and
tokens containing digits.

[Paired outcomes](results/paired.tsv) compare two methods on the same requests.
`won` means the `base` alone succeeded. `lost` means the `alternative` alone
succeeded. Consequently `won − lost` equals the difference in counts in the
local table for the named `metric`. The `given_both` columns restrict these
disagreements to cases in which both procedures acted.

## Giving more evidence and changing the origin

In the [specific comparisons](results/specific.tsv), each `count` is for
`method` out of `n` cases. `base_only` and `method_only` record the two
directions of disagreement. The condition `all` is local to that **measure**.

| Study         | Measure                                  | Population and question                                                                                                                                                                                                    |
| ------------- | ---------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `local`       | `given_split`, `given_join`              | On unique placements, supply the correct interval. How often are its contents recovered? `free_` methods received no site.                                                                                                 |
| `local`       | `given_opening`                          | Supply the interval and all but the first word following the mark. `available` means the actual answer was among the competing spellings.                                                                                  |
| `family`      | `split_issued`, `join_issued`            | On all eligible requests, how often does the entire proposal match?                                                                                                                                                        |
| `family`      | `inverse`, `constant`, `first_invariant` | Take openings where the learned movement applies. For the proposed text, when a unique inverse is available, check the inferred, fixed or first invariant position. An unavailable inverse misses.                         |
| `family`      | `continuation`, `parallel`               | On openings admitting the movement, match the first word after the first mark in the source or the other account, respectively. `competing` restricts the true word to one of the two learned alternatives.                |
| `echo`        | `continuation`, `parallel`               | Same two questions, now on all eligible single units. `repeat_anchored` requires both an anchor and an actual uncommon repeat.                                                                                             |
| `echo`        | `split_recovered`, `join_recovered`      | Give the reverse writer an output of `copied`. Count exact returns. Group `shared` requires support for the proposed forward change by both immediate neighbors. `new_mass` requires a repeated word absent from training. |
| `composition` | `old`, `family`, `future`                | On independent openings with the proposed new origin, recover the old occupant in the other account when present, in the narrower movement family, or predict the actual first word after the opening in the same account. |

A `continuation` or `future` proposal never receives the true continuation.
Authored pairs have no additional unit after the supplied single statement, so
use their `parallel` comparisons only. For the two orders of three-unit
construction see `composition` in the population table. `early` repeats first,
`late` moves first and `blind` means only the supplied sequence came back when
both inverse orders were tried.

## Reading votes

The reading stage is pending. Its assignment map `readings/mapping.tsv` retains
each method once per case. `uid` identifies an anonymous wording, shared if
multiple methods made the same proposal. `-` records no proposal. The judgments
in `readings/votes.tsv` give each presented wording three rows. See the
[rubric](readers.md).

```sh
python3 -m ai.training.simple.shapes.readback score
```

Once the packets are complete, this recounts the archived votes without opening
the corpus. In the resulting `scores.tsv`, `both` requires the same reader to
have judged a proposal natural and preserving the claims. `strict` counts a
positive judgment only if that reader also marked no assumption. Both columns
count a majority of these combined judgments. The `strict1`, `strict2` and
`strict3` columns keep the three independent assignments visible. `unanimous`
counts three positive strict judgments. `any_strict` counts at least one. In
`contrasts.tsv`, `won` and `lost` refer to the first method listed. `same`
counts identical proposals, excluding abstentions.
