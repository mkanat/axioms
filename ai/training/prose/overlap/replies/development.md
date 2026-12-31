# What did the writers actually assemble?

The [ledger check](README.md) reads every listed opening for each rule. A
**complete** reply has six real Masses. Its first training witness can lie
anywhere inside a training paragraph. When there is no witness, search completed
paragraphs of the current article, then the visible part of the current
paragraph. An **unsupplied** reply occurs in none of the three.

This is a development investigation. Different ledgers select different
openings, some after inspecting earlier development results. They overlap. Do
not sum them or use these conditional counts to rank overall writing quality. A
listed proposal can coincide with its fallback.

## Source of the proposed six

The three rightmost columns partition the replies absent from training.
`returns` and `columns` are the two [return](../../returns/plan.md) choices,
`opening` and `opening_column` the two [opening](../../opening/plan.md) choices.
Article history uses `history` for the one-site column fallback and `sixchange`
for the whole fallback. The [selective return](../../returns/support/plan.md)
keeps the original whole and column choices only where variation or agreement to
a boundary supports a move.

| Ledger         |    Listed |  Complete | Absent from training | Earlier paragraphs | Visible opening | Unsupplied |
| -------------- | --------: | --------: | -------------------: | -----------------: | --------------: | ---------: |
| returns        |   603,501 |   587,051 |              540,202 |                531 |          11,830 |    527,841 |
| columns        |   617,471 |   602,021 |              555,361 |                477 |           8,764 |    546,120 |
| opening        |   618,438 |   530,736 |               46,177 |                 49 |             352 |     45,776 |
| opening_column |   618,408 |   548,269 |               46,339 |                 42 |             111 |     46,186 |
| history        | 2,289,637 | 2,170,482 |            1,652,552 |          1,369,811 |         282,741 |          0 |
| support_whole  |    94,333 |    90,225 |               77,053 |                268 |           4,094 |     72,691 |
| support_column |   111,537 |   107,053 |               94,677 |                224 |           1,780 |     92,673 |
| sixchange      | 3,063,138 | 2,914,744 |            2,260,319 |          1,842,690 |         417,629 |          0 |

History frequently supplied an answer absent from training. Each of those
complete proposals occurred as a whole in the supplied article. The return and
opening rules also produced combinations with no such occurrence. The next
question is how often they matched the reference.

## Exact matches

Require the author also to have six real Masses. **Exact** means all six agree
in order. The next two columns restrict those exact matches. The last column
gives the number of opportunities for an exact unsupplied match among these
complete comparisons.

| Ledger         | Both complete |  Exact | Exact and absent from training | Exact and unsupplied | Unsupplied proposals with six left |
| -------------- | ------------: | -----: | -----------------------------: | -------------------: | ---------------------------------: |
| returns        |       544,008 | 15,421 |                          9,172 |                8,842 |                            488,074 |
| columns        |       557,084 | 15,182 |                          9,092 |                8,795 |                            504,479 |
| opening        |       498,078 | 25,012 |                          3,060 |                3,042 |                             42,961 |
| opening_column |       512,930 | 24,636 |                          3,028 |                3,009 |                             43,036 |
| history        |     2,048,333 | 79,057 |                         50,104 |                    0 |                                  0 |
| support_whole  |        85,582 | 10,619 |                          7,090 |                6,871 |                             68,656 |
| support_column |       101,398 | 10,399 |                          6,996 |                6,809 |                             87,501 |
| sixchange      |     2,734,575 | 87,693 |                         54,105 |                    0 |                                  0 |

Among its unsupplied proposals with six available, `returns` matched 1.81%
exactly. The corresponding fraction for `opening` is 7.08%, on a much smaller
set of other cuts. An omitted cut with a literal fallback cannot add an
unsupplied exact match. It can add a familiar exact match. Full-population
scores need those cuts too.

The selective whole rule kept **77.71%** of the exact unsupplied matches while
retaining **14.07%** of the broad unsupplied proposals with six left. On those
retained openings it matched 6,871 of 68,656 exactly (10.01%). The column rule
kept 77.42% of exact unsupplied matches on 17.34% of its corresponding
proposals, matching 6,809 of 87,501 (7.78%). The [subset check](retained.py)
verified that each retained reply, every available six-position witness and all
recorded shorter pieces were identical to those in the original ledger. These
rates condition on selection using development. See the selective
[results](results/dev-support.txt),
[exact counts](results/dev-support-exact.txt),
[subset counts](results/dev-support-retained.txt) and
[digests](results/dev-support.sha256).

The [full results](results/dev-primary.txt) include each ordered ledger's piece
widths and all prescribed signed pair comparisons.
[Digests](results/dev-primary.sha256) identify the input ledgers and the local
evidence files. The [distinct-answer check](results/dev-primary-exact.txt)
counts multiple opportunities on the same page and removes overlap in the answer
positions. See [how the answers break into pieces](construction.md).

## Does the signed count favor the better reply?

Use the sampled openings with at least five visible Masses where both proposed
sixes are complete and distinct. Compare fifteen position pairs crossing the cut
under the ledger proposal and under its own literal fallback. A win means the
**ledger** has more of those signed pairs observed. The last two columns
restrict to comparisons with a complete author answer where one candidate agrees
over more initial positions. Entries give **wins / ties / losses** for the
ledger's positional support in all three columns.

| Ledger         |            All distinct | Ledger agrees farther | Fallback agrees farther |
| -------------- | ----------------------: | --------------------: | ----------------------: |
| returns        |   774 / 44,743 / 16,432 |    67 / 2,644 / 1,310 |      11 / 2,899 / 1,466 |
| columns        |   536 / 45,583 / 16,123 |    42 / 2,396 / 1,260 |       6 / 2,597 / 1,266 |
| opening        |  1,436 / 34,022 / 6,596 |     209 / 4,329 / 719 |        22 / 3,272 / 633 |
| opening_column |    735 / 39,082 / 6,421 |     105 / 4,298 / 876 |        33 / 3,973 / 645 |
| history        | 2,984 / 20,721 / 27,464 |   727 / 5,531 / 5,029 |     147 / 1,515 / 1,952 |
| support_whole  | 1,141 / 39,975 / 19,318 |   192 / 9,237 / 5,540 |      15 / 2,071 / 1,122 |
| support_column |   815 / 40,313 / 19,757 |   109 / 7,870 / 4,776 |         8 / 1,490 / 849 |
| sixchange      | 4,498 / 22,451 / 19,986 | 1,001 / 5,705 / 3,439 |     106 / 1,446 / 1,188 |

The signed count often favors the fallback even when the changed reply agrees
farther. For instance, of 4,021 such `returns` changes, only 67 had more
crossing support while 1,310 had less. A count of positive training observations
can reward familiarity. It can also tie, leaving a question for joint
observations. This is consistent with the
[comparison to the author](../pairs/development.md).

The pattern persists when the changed reply agrees farther much more frequently.
For the selective whole rule there were 14,969 such comparisons and 3,208
favoring its fallback by initial author agreement. Reverting to the fallback
whenever its signed crossing count was greater would gain 1,122 of these
decisions and lose 5,540. The [joint check](joint/README.md) asks what happens
when both candidates already satisfy every specified pair.

## Further exchanges

These are additional ledgers recorded during development. The first six test
partner choices and controls. The last two are article-history extensions. Some
names refer to a new **position** for a word relative to another Mass. That can
be an observed six in its own right.

| Ledger    | Listed | Complete | Absent from training | Unsupplied | Both complete | Exact | Exact unsupplied |
| --------- | -----: | -------: | -------------------: | ---------: | ------------: | ----: | ---------------: |
| replies   | 31,711 |   28,214 |                    0 |          0 |        26,057 |   176 |                0 |
| novel     | 34,412 |   31,863 |                    0 |          0 |        29,335 |    35 |                0 |
| slot      | 56,025 |   49,804 |                    0 |          0 |        46,134 |   231 |                0 |
| exchange  | 34,412 |   31,863 |               31,276 |     31,276 |        29,335 |     6 |                4 |
| agreement | 20,604 |   18,055 |                    0 |          0 |        16,795 |   354 |                0 |
| unseen    |  3,085 |    2,755 |                    0 |          0 |         2,592 |   136 |                0 |
| J-rest    | 44,267 |   26,410 |               16,297 |     15,847 |        25,197 | 1,937 |              388 |
| E-rest    | 40,128 |   23,456 |               14,886 |     14,509 |        22,402 | 1,634 |              325 |

The exchange produced many combinations new across all supplied prose, but only
four exact matches among 28,808 unsupplied proposals with six left. Novelty
alone says little about which combination fits. The two history extensions also
made new combinations. J-rest and E-rest matched 388 of 15,022 and 325 of 13,785
unsupplied proposals with six left. See the
[full results](results/dev-partners.txt), [digests](results/dev-partners.sha256)
and [distinct-answer check](results/dev-partners-exact.txt).
