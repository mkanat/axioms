# Same local positions, different distances from the ends

The [initial comparisons](../README.md) suggested a distinction between
exchanges occurring alone and exchanges accompanied by a changed distance from
the beginning of the paragraph. The [follow-up plan](plan.md) separates these
observations, checks the other boundary and fixes the prior positional evidence
for the two alternatives at exactly equal values. This question was chosen after
examining the initial dictionary results.

For example, consider two invented observations of the same local interval.

| Earlier paragraph                              | Later paragraph                                  |
| ---------------------------------------------- | ------------------------------------------------ |
| Yesterday we saw a **large** bird take flight. | Last Tuesday we saw a **huge** bird take flight. |
| Yesterday we saw a **large** bird take flight. | Today we saw a **tiny** bird take flight.        |

In both, the two words immediately preceding and following the occupant stay
fixed. The earlier part of the paragraph changes. Only in the first does the
number of positions before the occupant change. The actual study requires
different acquisition articles and applies the spelling, case and exposure
controls in the plan. This example illustrates only the geometry.

## Selection

The [inventory](inventory.py) found 177,586 strict lowercase one-off exchanges
whose terms also had positive ordinary signed agreement and at least eight
ordinary articles each. Of these, 136,670 had a change in distance from Start or
End, 14,387 changed text elsewhere while preserving both distances, and 26,529
were the only change to their paragraph.

Two exchanges make a contest if they share the same original X in the same
chronological role. Their other terms Y and Z have the same number of words,
similar exposure to ordinary positions, and **exactly the same number of signed
positions in common with X**. Select one such contest per X and question by
hash.

| Question | Y                                  | Z                                                          | Possible contests | Selected X's |
| -------- | ---------------------------------- | ---------------------------------------------------------- | ----------------: | -----------: |
| position | Distance changed                   | Same distances, same sides of the surrounding text changed |               667 |          390 |
| other    | Same distances, other text changed | Only this exchange                                         |               374 |          288 |
| joint    | Distance changed                   | Only this exchange                                         |             3,651 |        1,470 |

The [development rehearsal](dev.txt) used ordinary articles outside the drawing
of all reading panels. For the position question 151 of 389 evaluable X's
occupied more new signed positions predicted through Y, 124 occupied more
through Z and 114 tied. The other two questions did not favor Y on this measure.
No reading judgments were collected on development passages.

## Reproduce

After the [main study's](../reproduce.md) training and primary packet
generation, run these commands from the repository root.

```sh
m=ai.training.revisions.meaning.offsets
d=ai/training/revisions/meaning/offsets
q=tmp/symbols/revisions/meaning/offsets
python3 -m unittest "$m.test_offsets"
python3 -m "$m.inventory"
python3 -m "$m.contrasts"
python3 -m "$m.positions" prepare
```

Run the following once per released split, changing `s` from `dev` to `test`.
Packet generation uses the primary key to exclude previously drawn articles and
constituents. It reads no verdicts.

```sh
s=dev
python3 -m "$m.panels" "$s"
python3 -m "$m.audit" "$s"
python3 -m "$m.positions" "$s"
python3 -m "$m.score" "$s"
cat "$q/$s.txt"
```

The [first hash list](before.sha256) binds the protocol to the original
experiment, code and [forecast hashes](forecasts.sha256). It was prepared after
the development checks and before test release.

```sh
sha256sum --quiet -c "$d/before.sha256"
sha256sum --quiet -c "$d/forecasts.sha256"
```

Use the separate [reader instructions](../reading_protocol.md), with `offsets/`
inserted before the packet directory. Score the saved primary and supplementary
ballots separately. The extra command is

```sh
python3 -m "$m.readings" "$d/ballots.txt"
```
