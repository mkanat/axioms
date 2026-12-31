# Writing a short description from the first paragraph

**Can a paragraph teach us what to say, and a second text teach us where to put
it?** This experiment uses [Similarity from Symbols](../../../symbols.md) to
write from an empty opening through an unknown End. It also continues a supplied
opening one Mass at a time or as a complete remainder.

Take a [development example](examples.md). An earlier short row says
`1974 studio album by Tom Jones`. A new paragraph has `compilation` in the same
interval between `is a` and `album by`. It also has a different Collection
between `singer` and `, released`. Both old occupants occur again in the earlier
short row. Transferring both gives

```text
1974 compilation album by engelbert humperdinck <end>
```

The wording matches the short description of the
[new article](https://en.wikipedia.org/w/index.php?oldid=1345244794) and is
absent as a consecutive interval from the paragraph and the training data. The
[original donor](https://en.wikipedia.org/w/index.php?oldid=1281305535) and new
article are by Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The example
changes capitalization, spacing and two intervals.

## Try it

From the repository root, using the small invented corpus

```sh
python3 -m ai.training.descriptions.write --example --trace \
  'The club visited West Darn during the spring and took a ferry to Isla for the tournament.'
```

Compare the unchanged earlier answer with the result after two placements. See
[the interface](usage.md) for supplied openings, your own paired text, an
explanation of repeated realignment and an example requiring two sources.

## What each row teaches

- **Mass.** Locate the same spelling or contiguous Collection in two long
  paragraphs. Find occurrences repeated between each old paragraph and its
  separate short description.
- **Mobility.** Hold exact positions on both sides of a differing interval
  fixed. Move a new occupant into the corresponding short-row position. Changing
  width changes subsequent positions. Voting across articles measures whether
  different observations agree on a whole output.
- **Meaning.** The article pairing is an observed relationship between two
  texts. A repeated occupant and its positions can suggest which part of the
  paragraph should supply a particular detail. A claim about facts or
  interchangeability needs another check. For example `moth` and `member` fit a
  long shared passage but give very different results in `species of ___`. See
  the [examples](examples.md) and [independent assessment](../checks/).

The [source](../../corpus/descriptions/) supplies 6,263,048 complete training
pairs, with 324,281,159 paragraph Masses and 32,321,628 description Masses. The
query has only the first paragraph and any explicitly supplied opening. There
are no page titles, external dictionaries, grammatical labels or trained
numerical parameters. The training evidence consists of the paired rows,
positions and counts.

[Follow the positions](positions.md) to see how a longer replacement moves End,
why checking the two origins separately admits extra possibilities and where the
final choice can still fail.

## Studies

| Question                                                                    | Design                                                                                      |
| --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Does transferring a repeated interval beat choosing an earlier description? | [Primary trial](plan.md), [exact decisions](decisions.md), [nested training sizes](size.md) |
| Can a new position disclose another one?                                    | [Repeat using modified long and short rows](again/plan.md)                                  |
| What should broader agreement and a change of origin do to a completion?    | [Development choices](breadth/plan.md)                                                      |
| Which positions should we write first?                                      | [Writing from either edge](direction/plan.md)                                               |
| Where was a correct answer available to the writer?                         | [Position and candidate coverage](support/plan.md)                                          |
| Can pages contribute different parts of a new answer?                       | [Minimum handoffs](direction/handoffs.md), [two-source constructions](combine/plan.md)      |

Read the [sequence of decisions](studies.md),
[development observations](development.md) and [table guide](results/README.md).
The [reproduction instructions](reproduce.md) distinguish issuing replies from
assessing them. The [independent reconstruction](verify/README.md) checks which
pages were retained and which placements and replies follow from them.
