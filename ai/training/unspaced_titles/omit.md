# What happens if we leave out one marker?

In `zetaisacity`, `ais` starts one letter before `isa`. Cutting at `ais` gives
`zet`. Leaving it out gives `zeta`. With this change, the triples recovered
33,404 complete test spellings. Almost all their advantage over the inferred
markers came from leads containing `mayreferto`.

This is an exploratory follow-up. We had already seen the
[original results](README.md), including examples of premature cuts. We kept the
two lists learned from training and tried each in full and with each one of its
four markers omitted. For each list we chose the version with the most exact
spellings on 71,624 development leads. Ties favored the full list, then the
first omission alphabetically. We kept those choices for every other comparison.

| Markers             | Dev letters | Test letters | Test with spaces |
| ------------------- | ----------: | -----------: | ---------------: |
| `isa isan was wasa` |      30,773 |       30,951 |           11,879 |
| `ais isa may was`   |      29,679 |       30,068 |           12,210 |
| `isa may was`       |      33,061 |       33,404 |           13,468 |

Both searches skip an initial `the` and cut at the first marker after at least
one retained letter. In the first list, `isa` already matches every `isan` and
`was` every `wasa`. The two selected searches therefore differ only in whether
`may` can end the title. The spaces column restores the same inferred breaks
inside each proposed span. Empty titles and abstentions count as misses.

## Where did the extra matches come from?

Across 71,432 test leads the selected triples gained 2,498 exact spellings and
lost 45 against the first list. With spaces they gained 1,604 and lost 15. We
then looked for `mayreferto` anywhere in each lead after deleting spaces and
folding case. The 3,231 leads containing it accounted for **2,463 of the 2,498
gains** in spellings and none of the losses.

All 2,463 cuts landed directly before `mayreferto`. To check this, we counted
leads that began, after skipping `the`, with the complete title spelling
immediately followed by `mayreferto`. Of those 2,472 leads, the selected triples
recovered 2,463 spellings. An earlier marker cut the other nine short.

| Test group                      |   Rows | Inferred letters | Triple letters | Inferred with spaces | Triples with spaces |
| ------------------------------- | -----: | ---------------: | -------------: | -------------------: | ------------------: |
| Without `mayreferto`            | 68,201 |           30,855 |         30,845 |               11,811 |              11,819 |
| Unseen spelling                 | 29,593 |           12,402 |         12,533 |                3,613 |               3,670 |
| Unseen and without `mayreferto` | 29,279 |           12,400 |         12,388 |                3,613 |               3,612 |

An unseen spelling is nonempty and absent as a contiguous string from every
training lead with spaces removed. These groups overlap.

As a further check, we took the 1,033 of 63,625 November 2023 Encyclopedia test
pages whose IDs were absent from all three May 2026 Structured splits. We used
the same 2026 markers and divider. The selected triples got 366 spellings
against 326, and 149 against 127 with spaces. Among the 975 leads without
`mayreferto` those counts were 325 against 326, and 127 each. These are selected
English Wikipedia pages. Different page IDs can still share text.

## Reproduce

Prepare the two [Wikipedia snapshots](../corpus/README.md) and run the original
`structured` stream, `inferred`, `bare` and `novelty` steps for development and
test. The [script](omit.py) checks both unchanged letter searches against the
saved predictions. In the [full table](omit.tsv), `-` keeps all four markers,
`selected` flags each development choice and `offered` counts nonempty answers.
Changes, gains and losses are relative to the full inferred list in each group.

```sh
python3 -m doctest ai/training/unspaced_titles/omit.py
python3 -m ai.training.unspaced_titles.omit | cmp ai/training/unspaced_titles/omit.tsv -
```
