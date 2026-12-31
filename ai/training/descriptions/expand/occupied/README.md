# Recognizing a position that is already occupied

A [first experiment](../reading.md) gave a second article to phrases that
already had one. Here we let substitutions learned from training reveal when the
description occupies a position in the proposed connector. The
[follow-up plan](plan.md) fixes the rule, inputs and scores. For example, the
following two requests are about the same fictional place.

| Name           | Description                             | Proposed sentence after checking positions                 |
| -------------- | --------------------------------------- | ---------------------------------------------------------- |
| Sable Crossing | only bridge across the River Tarrow     | Sable Crossing is an only bridge across the River Tarrow.  |
| Sable Crossing | the only bridge across the River Tarrow | Sable Crossing is the only bridge across the River Tarrow. |

Suppose the connector is `is a`. A training alternative `is an` differs in one
position. So does `is the`. Now a description starting with `the` can supply
that last position and the writer adds only `is`. The word `the` need never be
listed in the program. The same check on the shorter request lacks that
evidence. The [two requests](../prompts/names.tsv) are answered independently.

Examples restore ordinary capitalization and punctuation spacing.

## New readers and new prompts

Twelve fresh agents each read 32 cards. After deduplicating repeated proposals
there were 180 distinct displays plus 12 controls, each read twice. All 24
control responses matched the anticipated grades. On the other displays the two
readings agreed on 178 sentence judgments, 180 judgments of full meaning and 180
support grades. Each reader saw at most one card per fictional subject. No
questions were omitted. The earlier [limits on agent judgments](../reading.md)
still apply.

The table counts acceptance by **both** readers under the
[same rubric](../rubric.md). The second and third columns cover the 60 expanded
forms. The compact column covers the same 60 names with fewer words supplied.
The last column requires identical output and acceptance of both forms.

| Writer                              | Supplied noun phrase, 30 | Supplied predicate, 30 | Expanded total, 60 | Compact total, 60 | Same and accepted, 60 |
| ----------------------------------- | -----------------------: | ---------------------: | -----------------: | ----------------: | --------------------: |
| Original statement writer           |                        0 |                      0 |                  0 |                32 |                     0 |
| Overlap with the chosen connector   |                       12 |                      3 |                 15 |                32 |                    11 |
| Overlap with supported alternatives |                       29 |                     30 |                 59 |                32 |                    31 |

On the expanded requests, alternatives gained 59 cases and lost none against the
original. Against direct overlap they gained 44 and lost none. Every revised
expanded introduction read as a sentence to both agents. Both marked one
unsupported addition.
`Cloudfern was a European manufacturer of folding bicycles.` uses a past status
that was never supplied. All 30 [full predicates](../prompts/predicates.tsv)
needed just the supplied name and final punctuation. Every one of these was
written that way. Even an operation that always concatenated these two inputs
would get those predicate words. The question was when to leave the intervening
positions empty.

## Can it infer the words if omitted?

On the compact requests the three methods made the same proposals. Both readers
accepted 32 of the 60, the first group accepted 32 and the second 34. That is a
different result from handling a supplied phrase. We can also check the exact
Masses left out by the authors. Count recovery of the immediately preceding
article in the noun set and the entire missing prefix in the predicate set.

| Compact request                    | Count | Exact recovery | Accepted |
| ---------------------------------- | ----: | -------------: | -------: |
| Ordinary article                   |    16 |             16 |       16 |
| Article where spelling can mislead |     8 |              3 |        2 |
| Definite description               |     6 |              4 |        4 |
| Present predicate                  |    12 |              9 |        9 |
| Past predicate                     |     8 |              0 |        1 |
| Plural predicate                   |    10 |              0 |        0 |

For example `Marra Voss is a honorary member of the pilots' guild.` demonstrates
a limitation of written initial letters.
`Shiverpears is a small yellow fruits with a peppery aftertaste.` demonstrates a
limitation of restricting the connector to two positions. Supplying
`an honorary` or `are small` at the beginning of the description avoided both
errors.

The first panel motivated the rule. It would be misleading to interpret its new
behavior on the particular forms chosen for the second panel as an estimated
gain on general English. On the real publisher descriptions the rule rarely
fired. The [next experiment](../slots/plan.md) tries a different use of
positions for the missing first Mass.

## Reproduction

From the repository root, after preparing the original
[training observations](../methods.md), run

```sh
x=ai/training/descriptions/expand
d=ai.training.descriptions.expand
sha256sum -c "$x/panel.sha256"
sha256sum -c "$x/occupied/authors.sha256"
sha256sum -c "$x/occupied/design.sha256"
python3 -m "$d.occupied.learn"
python3 -m "$d.occupied.surfaces" issue
python3 -m "$d.occupied.score" score
```

The [grade archive](readings.tsv) contains packet hashes and grades. The
original readers supplied separate files in
`tmp/symbols/descriptions/expand/occupied/fresh/responses/` and `collect`
archived them once. The `score` step regenerates packet digests and reports
`quality.tsv`, `contrast.tsv` and `checks.tsv` in the parent of that directory.
The [real-article check](articles.py) uses the earlier `width_modal` statements.
It also reports counts for requiring a full-length connector in the alternative
test.
