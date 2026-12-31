# Three development cases illustrating the checks

These examples were chosen after seeing the outcomes on the 62,713 development
openings. They illustrate decisions behind the [protocol](plan.md). Keep their
results separate from the final test.

## A new occupant

In the
[Ormeniș training example](https://en.wikipedia.org/w/index.php?oldid=1352112410)
the phrase `Augustin village` became `the village of Augustin`. The retained old
positions occurred on 13 training pages. Eleven pages supplied the movement.
With `village` as origin the other Mass went from −1 to +2. In the
[Dridu article](https://en.wikipedia.org/w/index.php?oldid=1342351355) the
program found `Moldoveni village` and wrote `the village of Moldoveni`. Only one
of the two exact movers had crossed in this role before. That single local
change recovered the complete later paragraph.

## A new pair

In
[the 1985 Argentine legislative election article](https://en.wikipedia.org/w/index.php?oldid=1331122336),
one movement put `1985` after `on 3 November` in a statement about an Argentine
election. Five of nine training pages carrying the old positions supported that
change. The writer supplied the entire opening clause in
[another election article](https://en.wikipedia.org/w/index.php?oldid=1331171120).

```text
Earlier    The Argentine legislative elections of 1987 were held on 6 September
Proposed   Legislative elections were held in Argentina on 6 September 1987
```

The year moved from −3 to +3 relative to the start of the date. Neither exact
Collection had moved in that role. The predicted clause and both flanks were
right. Other text changed as well, so the full paragraph comparison gave no
credit.

## The proposed change occurs but a neighbor changes

In the
[Don Breaux article](https://en.wikipedia.org/w/index.php?oldid=1351527721) the
writer changed `a former American` to `an American former`, following a
[movement in the Bob Valesente article](https://en.wikipedia.org/w/index.php?oldid=1326157652)
supported by four of six training pages. The later version added `professional`
before `football player`. The proposed interior appeared, yet the bounded test
scored a miss. The writer had retained the old words immediately to its right.

Among 150 majority proposals, 106 new interiors appeared somewhere in the later
paragraph with 91 retaining both flanks. Only 21 completely recovered the
passage, versus 19 already right by copying. The gap between local and full
recovery motivated the supplementary whole-paragraph decision. This example also
illustrates the separate interior-only check and the
[return to a displaced word as origin](neighbor/plan.md).

To inspect all three after the [development run](run.md) use

```sh
python3 -m ai.training.revisions.movement.replay leads 395097 486205 4046 \
    --split dev --method majority
```

The quoted material is adapted from English Wikipedia contributors in the
[2023 release](../../corpus/articles/README.md) and the linked
[2026 revisions](../../corpus/links/README.md), with token spacing, reordering
and truncation. Those excerpts retain
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
