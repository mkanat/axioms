# When should a visible name favor a literal continuation?

The [development results](development.md) suggested checking one more Collection
before writing the proposed initials. We
[specified the comparison](intention.md) after seeing the main experiment's
overall test scores, while counting training occurrences and before inspecting
test results by the proposed long form. This is an exploratory follow-up. It
leaves all scores in the [main study](../README.md) and
[exposure analysis](README.md) unchanged.

## One decision

Take the writer's own long form L and proposed short form w. If training
contains `L (` somewhere but never `L ( w )`, return to Literal. Fold case when
looking these up. This uses only the visible text, the writer's choice of
letters and training evidence. Keep the same test of the full spelling even when
producing just one token.

Two development examples show the tradeoff. The tokenized passages come from
[Wikipedia contributors](../../corpus/README.md).

- After [Indonesian National Military](https://en.wikipedia.org/?curid=4409435)
  the writer chose `INM )`. The only
  [training opening](https://en.wikipedia.org/?curid=5309120) with those three
  words continued `TNI )`. Literal picked this up after `Military (` on seven of
  275 occasions and gave the author's answer.
- After [Little Flower Academy](https://en.wikipedia.org/?curid=5328917) the
  writer chose `LFA )`, correctly. The only
  [training opening](https://en.wikipedia.org/?curid=39253138) with the full
  name continued `Holy Spirit Academy`. Returning to Literal gave `FBA )` and
  lost an exact match. Here Literal used `Academy (`, where that answer appeared
  411 times in 15,897 observations.

## Results on all openings

Each row compares the writer with and without the exception. Test has 406,365
opportunities on 50,559 pages. The final column counts pages with a net gain or
loss, omitting ties. Some triggered decisions already agreed with Literal.

| Positions | Writer  | Before |  After | Triggered | Changed | Gained | Lost |  Net | Pages better / worse |
| --------- | ------- | -----: | -----: | --------: | ------: | -----: | ---: | ---: | -------------------: |
| Two       | Prefer  | 77,899 | 77,968 |     1,744 |   1,740 |    175 |  106 |  +69 |            158 / 101 |
| Two       | Revised | 77,776 | 77,973 |     4,756 |   4,751 |    332 |  135 | +197 |            292 / 127 |
| One       | Prefer  | 93,832 | 93,918 |     1,371 |   1,366 |    186 |  100 |  +86 |             167 / 95 |
| One       | Revised | 93,674 | 93,904 |     3,559 |   3,553 |    358 |  128 | +230 |            322 / 121 |

For the primary comparison here, Prefer on two positions, the improvement is
0.017 percentage points. Leaving out any one page gives a net gain between 66
and 71. Both writers still miss most of these positions.

Neither part of the condition by itself helped. Entries are changes in exact
matches on the full test set relative to the original writer. The development
column shows the combined condition on 400,530 development openings.

| Positions | Writer  | Only require `L ( w )` absent | Only require `L (` present | Both | Both on development |
| --------- | ------- | ----------------------------: | -------------------------: | ---: | ------------------: |
| Two       | Prefer  |                          −699 |                       −466 |  +69 |                 +57 |
| Two       | Revised |                          −524 |                       −390 | +197 |                +204 |
| One       | Prefer  |                          −585 |                       −426 |  +86 |                 +83 |
| One       | Revised |                          −361 |                       −348 | +230 |                +221 |

The two-position Prefer results show why. Restoring Literal when the opening
itself had never been seen would lose 768 net matches. Restoring it when the
complete combination had been seen would lose 535. The exception spares both
groups. Its [implementation](exception.py) reads a cache of training counts and
consults only the two sequences derived from the proposed positions.
[Reproduction instructions](README.md#reproduction) include the counts for each
comparison.
