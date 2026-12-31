# How an alternative occupant enters the comparison

These are selected examples from the development part of the
[three-use task](roles.md), in the left-only view. The adapted text from the
linked revisions is by English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We separate
punctuation and in places shorten the visible passage for display. All
comparisons fold case.

## Kenya

[Andrew Cole, 7th Earl of Enniskillen](https://en.wikipedia.org/w/index.php?oldid=1216344433)
uses `Kenya` in three different paragraphs. The first link goes to Kenya and the
second to Kenya Airways. Which earlier use should we align with the third?

| Use | Six positions to the left and X            | Eligible constraints        | Best alternatives |
| --- | ------------------------------------------ | --------------------------- | ----------------: |
| A   | a British peer and landowner in **Kenya**  | peer at −4, landowner at −2 |                14 |
| B   | is a former managing director of **Kenya** | managing at −3              |             1,381 |
| C   | return to Kenya , Cole joined **Kenya**    | Cole at −2                  |               594 |

All three sets omit `kenya`. For A every retained alternative has appeared at +4
relative to `peer` and +2 relative to `landowner`. Each constraint has at least
three training articles behind it. Different articles can supply the different
constraints.

For B and C take `gordon` as one example. In eight training articles this Mass
occurs three positions after `managing`. In four it occurs two positions after
`cole`. Compare `managing director of Gordon` in
[Francis Towle](https://en.wikipedia.org/w/index.php?oldid=1298263516) with
`Cole and Gordon` in
[Bridge of Awe](https://en.wikipedia.org/w/index.php?oldid=1349447121). These
placements suffice to admit `gordon` to both sets. Even this example shows why
the interpretation is difficult. A shared spelling can itself participate in
many different Collections.

C shares **86** alternatives with B and none with A. It picks B and transfers
the next Mass, `Airways`. This matches both the destination and the next
position. No literal cue compared here matched. The reversed positions also pick
B.

## Amtrak

A different outcome comes from
[Stanwood station](https://en.wikipedia.org/w/index.php?oldid=1299181635).

| Use | Visible ending                                   | Eligible constraint | Alternatives | Shared with C |
| --- | ------------------------------------------------ | ------------------- | -----------: | ------------: |
| A   | served by intercity **Amtrak**                   | intercity at −1     |           78 |             7 |
| B   | Vancouver service was suspended after **Amtrak** | Vancouver at −5     |          631 |            60 |
| C   | four daily trips on **Amtrak**                   | trips at −2         |          611 |               |

The two fractions are 7/682 and 60/1,182. The latter is greater. The writer
aligns C with B, whose label identifies Amtrak, and transfers `took`. C
continues `Cascades`. Both C and A link to Amtrak Cascades. Reversing the
positions also makes the wrong choice here.

These were questions 20 and 120 counting from zero in `dev/linked`. The
[traces](reproduce.md) contain the sets' sizes, intersection sizes and the first
shared alternative from the third occurrence. They also record the direct
comparisons, which tie on both of these examples. See the
[whole comparison](README.md) for the frequency of these outcomes.
