# What the last fifteen positions miss

The [Kofçaz introduction](https://en.wikipedia.org/?curid=4105292) begins
`Kofçaz is a town in Kırklareli Province in the Marmara region of Turkey . It is`.
At this cut the [literal writer](../README.md) has four exact matches to the
last fifteen positions. Their next six tokens tie.

| Training lead                                          | First Mass  | Next six after alignment           |
| ------------------------------------------------------ | ----------- | ---------------------------------- |
| [Pınarhisar](https://en.wikipedia.org/?curid=4106141)  | pınarhisar  | the seat of pınarhisar district .  |
| [Vize](https://en.wikipedia.org/?curid=4116897)        | vize        | the seat of vize district .        |
| [Pehlivanköy](https://en.wikipedia.org/?curid=2201753) | pehlivanköy | the seat of pehlivanköy district . |
| [Babaeski](https://en.wikipedia.org/?curid=3079479)    | babaeski    | the seat of babaeski district .    |

Each lead uses its own first Mass in the fourth open position. Counting that
position as a return changes four votes of one to one vote of four. Writing
`the seat of kofçaz district .` recovers the held-out text. This uses a relation
**within** each row to
[align a Collection across rows](../../../../symbols.md#alignment-of-collections).
It gives evidence for Mobility. The town and district can be different things
even though they share a name, so no equality of Meaning follows.

## What was allowed to move

This [follow-up](plan.md) compares the same openings chosen by the
[parent experiment](../../README.md). It requires training support for an
alignment of the form `X B … C`. X is the opening Collection and B follows it. C
ends at the cut. The same two Masses after X and the same final three must occur
on at least three training pages with at least three different Xs that return in
the next six positions. This screen favors places where returns might work. The
[separate unrestricted experiment](../open/README.md) removes the screen.

Keep the longest continuous suffix S found on at least three training pages. For
each occurrence of S, ask if the opening X of that row reappears starting in its
next six positions. X must fit before S on both sides. Use the earliest complete
return and the longest eligible X there. X has one to five positions, alphabetic
ends and at least one alphabetic Mass seen fewer than 100,000 times. A new
spelling qualifies.

- **One** allows just the first Mass in the training row and prompt.
- **Shared** takes the recipient X width from the parent alignment.
- **Own** takes the most frequent returned width permitted in the prompt. Ties
  use the first witness. If none qualify, use the shortest legal width.

Replace each return with markers for the recipient's X, shifting later words to
accommodate it. Unmarked occurrences keep their literal spelling. Count one vote
per occurrence for the complete next six or through End if earlier. Break ties
by training order. If a proposal containing a return wins with at least two
votes, fill in its markers from the opening. Otherwise use the
[Whole literal answer](../README.md). The parent's **Prefer** uses B and C to
choose its own witnesses and takes the same fallback. When trying two rules, use
the first marked winner that qualifies, then Whole.

## Free continuations

Six counts exact uninterrupted replies with at least six real tokens ahead. Next
and Full count End too. Full requires everything through six positions or any
earlier End. Gains and losses compare exact sixes against Whole on test. The
clear column excludes leads repeated in full or sharing at least 32 consecutive
tokens with any training paragraph.

| Rule               | Development six | Test next | Test full | Test six | Gains | Losses | Clear test six |
| ------------------ | --------------: | --------: | --------: | -------: | ----: | -----: | -------------: |
| Openings           |         234,165 |   271,011 |   271,011 |  231,001 |       |        |        213,122 |
| Whole              |          22,592 |   121,209 |    42,605 |   22,500 |       |        |         15,916 |
| One                |          24,288 |   122,646 |    44,584 |   24,086 | 1,701 |    115 |         17,313 |
| Shared             |          24,236 |   123,067 |    44,541 |   24,167 | 1,960 |    293 |         17,403 |
| Own                |          24,580 |   122,896 |    44,954 |   24,444 | 2,088 |    144 |         17,593 |
| Prefer             |          24,666 |   122,758 |    44,961 |   24,577 | 2,413 |    336 |         17,770 |
| Prefer then Shared |          24,538 |   123,285 |    44,813 |   24,488 | 2,510 |    522 |         17,713 |
| Shared then Prefer |          24,351 |   123,272 |    44,627 |   24,320 | 2,340 |    520 |         17,578 |
| Prefer then Own    |          24,882 |   123,180 |    45,217 |   24,795 | 2,679 |    384 |         17,972 |
| Own then Prefer    |          24,696 |   123,164 |    45,057 |   24,618 | 2,489 |    371 |         17,789 |

Using a second source of returns can help or hurt. After Prefer declines, Shared
loses 89 exact sixes on balance while Own gains 218. Where both Prefer and Own
act, Prefer alone gets 349 replies right and Own alone 172. The order matters.
Against Whole, Prefer then Own gains on 928 test pages and loses on 205 by net
exact sixes. Many nearby cuts on one page can reflect one return.

### Is it the spelling, the width or the anchor?

- **Move the wrong positions.** Preserve the vote, offset and width, but start
  one Mass later in the prompt. Own falls from 24,444 exact sixes to 22,101 and
  Shared from 24,167 to 22,068. Both fall below Whole.
- **Vary the extent of X.** Own beats Shared by 277 exact sixes. Among openings
  where both act and give different replies, Own alone is right 546 times and
  Shared alone 258. Allow X to overlap S while still visible and Own reaches
  24,470, Shared 24,081 and One 24,086. The small change for Own provides little
  reason to prefer either boundary.
- **Hold the final anchor fixed.** On 49,004 test openings where S equals C,
  Whole gets 485 sixes, Own 980 and Prefer 1,160. When S extends farther back,
  those counts become 22,015, 23,464 and 23,417 of 181,997. The populations
  differ. Shortening S to C everywhere while keeping Shared's width gives
  23,510. This changes which appearances count and still lets only one donor
  width vote per occurrence. The [paired B test](hide/README.md) matches the
  parent counting procedure exactly.

## Reproduce

Run the [parent](../../README.md) and [literal](../README.md) experiments first.
The [replay](audit.py) takes the original spellings, enumerates all possible
complete return widths, then compares every winning vote and earliest witness
against the [writer](write.cpp). The two programs use the same training index
and agreed on all 229,081 distinct development endings and 226,589 test endings,
including the shorter C comparisons. Searching them required 96,652,761 and
96,547,247 visits to training occurrences, respectively. A training site can
contribute to several endings.

```sh
python3 -m unittest ai.training.recurrence.suffix.returns.test_returns
sha256sum -c ai/training/recurrence/suffix/returns/before.sha256
for split in dev test
do
    python3 -m ai.training.recurrence.suffix.returns.write "$split"
    python3 -m ai.training.recurrence.suffix.returns.score "$split" > "tmp/symbols/recurrence/suffix/returns/$split.score"
    python3 -m ai.training.recurrence.suffix.returns.audit "$split"
done
sha256sum -c ai/training/recurrence/suffix/returns/results.sha256
```

In each tab-separated table, a vote field records recipient width, votes, tie
flag, first supporting position in the training index, donor width, offset and
the proposed spellings. Offset six means no transfer. A dash means the recipient
width was unavailable. The tables include single-vote winners and unmarked
winners before the switch to Whole.
