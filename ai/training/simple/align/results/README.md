# Reading the tables

Each file is tab-separated. The [guide](../guide.md) describes the fields and
checks for each comparison. The [original ranking rules](../direct.md) apply to
every direct table. All counts concern openings of at most 96 positions.

## Training

The [first vote](train.direct.tsv) and
[additional perspectives](train.sequence.tsv) used only the text in the two
independent piles. Both title cohorts competed together. The
[two-choice namesake comparison](train.rivals.tsv) starts with suggested
alternatives and asks a different question.

The [training correspondences](train.exchanges.tsv) are the single-word
observations induced after two-way confirmation. An entry can supply information
about the topic, position or conventions of a paragraph while licensing no
direct exchange of the words. The [worked examples](../worked.md) trace specific
rows to their origins. A correct link identifies the item assigned to a page and
leaves the truth of any sentence on that page unresolved.

## Other questions

Each column uses training plus the named split. The tables count only questions
in that split. The two cohorts partition the sample within a direction and
projection. Add their counts for a combined proportion. Use the `all` group
wherever present for an undivided sample. The diagnostic groups overlap, as do
many of the queries in the two directions.

| Comparison                                             | calibrate                                  | dev                                  |
| ------------------------------------------------------ | ------------------------------------------ | ------------------------------------ |
| Original proposals and 14 ballots                      | [direct](calibrate.direct.tsv)             | [direct](dev.direct.tsv)             |
| Use all common spellings                               | [unrestricted](calibrate.unrestricted.tsv) | [unrestricted](dev.unrestricted.tsv) |
| Hold shared words fixed                                | [positions](calibrate.positions.tsv)       | [positions](dev.positions.tsv)       |
| Distinguish a namesake                                 | [rivals](calibrate.rivals.tsv)             | [rivals](dev.rivals.tsv)             |
| Replace a spelling                                     | [transfer](calibrate.transfer.tsv)         | [transfer](dev.transfer.tsv)         |
| Keep the spelling and add a possible agreement         | [addition](calibrate.addition.tsv)         | [addition](dev.addition.tsv)         |
| Require both endpoints free                            | [reciprocal](calibrate.reciprocal.tsv)     | [reciprocal](dev.reciprocal.tsv)     |
| Offer several perspectives                             | [sequence](calibrate.sequence.tsv)         | [sequence](dev.sequence.tsv)         |
| Remove all reciprocal choices and repeat               | [remainder](calibrate.remainder.tsv)       | [remainder](dev.remainder.tsv)       |
| Exclude identical spellings                            | [disjoint](calibrate.disjoint.tsv)         | [disjoint](dev.disjoint.tsv)         |
| Compare projected words on related and unrelated pages | [coincidence](calibrate.coincidence.tsv)   | [coincidence](dev.coincidence.tsv)   |
| Break down the source of the excess                    | [contributors](calibrate.contributors.tsv) | [contributors](dev.contributors.tsv) |

## Verification

The [training files used in the later experiments](observations.sha256) include
the input tables from the [interval experiment](../../mobility/plan.md). The
saved digests identify the exact files used locally. The per-split digest lists
are for the local choices before scoring. They also include other fixed
intermediate records used in the comparisons. Verify each list from the
repository root after generating the inputs.

- [train](train.answers.sha256)
- [calibrate](calibrate.answers.sha256)
- [dev](dev.answers.sha256)

For independent calculations, see the [replay](../checks/README.md),
[other ways of hiding words](../checks/suffix/README.md) and
[expanded collection](../open/README.md).
