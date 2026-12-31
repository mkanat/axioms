# A generated name becomes the next origin

> Wally Berger was born in **Chicago, Illinois in 1905 and died in Redondo
> Beach, California in 1988.**

The program supplied the bold continuation. It learned the two-event form in the
[previous study](../transfer/README.md) and extended each name by another run of
capitals across a comma. We restored ordinary punctuation spacing for display.
All six fields match
[SABR's record for Berger](https://sabr.org/bioproj/person/wally-berger/).

Where did **Illinois** come from? In
[Berger's 2023 article](https://en.wikipedia.org/?curid=2772776), the fifth
paragraph after the lead supplies Chicago. The token `Illinois` occurs nowhere
on that page. Changing the origin to Chicago gives 10,674 other articles with
`in Chicago , Illinois`, the most observed occupant of that next position. The
first page supplying these letters is about
[acting](https://en.wikipedia.org/?curid=2032). The second location had a
different path. The passage about Berger's death already supplied Redondo Beach
followed by California.

## Does this transfer?

We kept the previously generated names U. After each U take a capitalized run V
immediately following the observed connector, a comma. If there is none, move to
that U in other training pages. Prefer the V observed in `in U , V` on the most
pages. Break ties by the first observation in a table ordered by page and then
spelling. Reuse the actual letters. No state list, state abbreviations, country,
reference date, or correct city is available to the [writer](generate.py). It
can produce other kinds of names here.

The main test isolates what happens **after** the procedure gets a city right
but there is no following name at that occurrence. We identify that subset only
when [scoring](evaluate.py). The first group is the previous 9,174 people with
new state labels. The second has **1,518 additional people** whose game dates
were incomplete. Both come from the
[SABR Lahman Database](https://sabr.org/lahman-database/).

| Next name after a correct city without a local continuation | Earlier 714 events | Additional 116 |
| ----------------------------------------------------------- | -----------------: | -------------: |
| Same city and comma elsewhere in this person's article      |                287 |             83 |
| **Most widely observed V for this U in other articles**     |            **664** |        **110** |
| Rotate V by half the discovery observations                 |                110 |              7 |
| Most frequent V regardless of U                             |                115 |              7 |
| Copy U                                                      |                  4 |              2 |
| Take the other event's projection                           |                247 |             11 |

The intact U,V observations gained 557 correct continuations and lost three
against the rotation on the earlier panel. They gained 103 and lost none on the
additional panel. This is where keeping the identity of the next Mass helped.
Asking only whether V was among the names ever allowed in that position gave
[very similar decisions after rotation](../transfer/README.md).

The rotation preserves the number of rows and the frequencies of both names. It
creates 5,570 duplicate combinations of page, U and V among 3,356,148 rows. The
original control counted all rotated rows. Counting each resulting combination
only once changes two earlier conditional predictions, giving 109 correct
instead of 110. It leaves the additional panel unchanged.

Conditioning on a successful first step makes a large difference. Of 3,314
earlier and 308 additional cases with **any** selected city string and no
following run, only 772 and 128 next names respectively matched the state,
including cases where the city itself was wrong.

## Complete sentences

A separate agent prepared the [held-out answers](../baseball/states.md) using
countries and codes from SABR and spelled-out names from
[USPS Appendix B](https://pe.usps.com/text/pub28/28apb.htm). The test covers US
events with a mapping. The program generated outputs for everyone. Scoring a
whole sentence requires both states scorable. Keep every missing page and
abstention in that denominator.

| Rule                                              | Earlier complete | All six of 8,659 | Additional complete | All six of 1,439 |
| ------------------------------------------------- | ---------------: | ---------------: | ------------------: | ---------------: |
| Immediate V at the same occurrence only           |            1,894 |            1,477 |                  92 |               54 |
| First such pair anywhere on the subject page      |            2,160 |            1,652 |                 108 |               61 |
| Other articles only                               |            3,723 |            1,173 |                 196 |               45 |
| **Immediate V then other articles**               |        **3,857** |        **1,851** |             **204** |           **70** |
| Same, requiring earlier strict support for each U |            2,535 |            1,783 |                 155 |               69 |
| Immediate V then rotated pairs                    |            3,857 |            1,541 |                 204 |               56 |
| Immediate V then most frequent V                  |            3,874 |            1,545 |                 206 |               56 |

The principal procedure yielded 1,851/8,659 and 70/1,439 fully correct
continuations, or 1,851/7,700 and 70/1,119 among matched headings. Among
scorable people with different state labels, all six fields matched for
936/4,079 and 50/929. An [exact search](audit.py) found no complete sentence or
full continuation after `was born in` in a single training paragraph, including
incorrect outputs.

The additional cohort is a difficult transfer even before requesting the second
names. Of all 1,518, 1,179 matched a heading. The earlier four-field rule got 77
complete sets of facts, compared with six from the introduction and 59 from word
and number alone. The [cohort](../baseball/extra.md) uses different record
availability criteria. This comparison does not establish why coverage is lower.

## Does absence from the article make the projection harder?

An initially surprising result is 152/152 and 13/13 exact continuations when the
first city was correct, the local V unavailable and the state name absent as
whole tokens from the article. These are repetitions of just **26 city
spellings** across 147 people. Every one of the seven additional city spellings
also appears in the original 26. Chicago, Philadelphia, Cincinnati and Los
Angeles account for 111 of the 165 events. Even the least frequent winning pair
occurred on 2,004 discovery pages. This is a highly selected subset.

| Filter on events with the state spelling absent | Earlier | Additional |
| ----------------------------------------------- | ------: | ---------: |
| All such events on matched pages                |   4,117 |        805 |
| The program got the city right                  |     201 |         22 |
| City right and no competing local V             |     152 |         13 |
| City and state right                            |     152 |         13 |

In the full sentences, 77 earlier successes and four additional successes
required at least one state spelling absent from the page. Seventeen and one
respectively required two. These checks concern exact spellings. An article
could communicate the state through other Masses.

A right city and state also need not establish the correct event. For player ID
`flynnge01` the [matching article](https://en.wikipedia.org/?curid=15166774) is
about a composer. A Chicago mention about work gives the right city, and the
projection gives Illinois, for the player's death. The year and entire sentence
fail.

## The same Mass can name different places

For [Don Erickson](https://en.wikipedia.org/?curid=30955255) the passage about
his death supplies Springfield alone. Other articles favor Massachusetts on
1,332 pages. The earlier paragraph gives Springfield, Illinois. In the pooled
conditional test, 21 events have a city spelling associated with multiple state
targets in that test. Eleven of these projections are right. Even across the
easier, full conditional set, 774/830 exact events become 195/245 distinct
city–state spellings.

As a check **after scoring**, we tried looking for the same U followed by a
comma and V elsewhere on the subject page before using other articles. That
corrected Erickson's state. It gained 19 complete sentences and lost nine on the
earlier panel. It gained none and lost one on the additional panel. A repeat of
the entire Collection on the same page can also refer to the wrong place.

## Reproduce

First follow the [previous study's instructions](../reproduce.md), then prepare
the [extra names](../baseball/extra.md) and the
[state labels](../baseball/states.md). The [pre-scoring plan](plan.md) records
which fields were still unseen. The [replay](replay.py) removes an additional
1,180 matching article headings. It checks the 1,150 deleted observations and
recovers 3,356,148 ordered U,comma,V observations. The leading sentence frames
and connector stay unchanged.

```sh
python3 -m unittest ai.training.paragraph_facts.regions.test_regions
python3 -m ai.training.paragraph_facts.baseball.extra
python3 -m ai.training.paragraph_facts.baseball.states
python3 -m ai.training.paragraph_facts.regions.generate
sha256sum --quiet -c ai/training/paragraph_facts/regions/before.sha256
sha256sum --quiet -c ai/training/paragraph_facts/regions/outputs.sha256
python3 -m ai.training.paragraph_facts.regions.evaluate
python3 -m ai.training.paragraph_facts.regions.audit
python3 -m ai.training.paragraph_facts.regions.audit --example 'Wally Berger'
python3 -m ai.training.paragraph_facts.regions.audit --deduplicate
python3 -m ai.training.paragraph_facts.regions.audit --overlap
```

The earlier city decisions are fixed outputs from the preceding study. Its
discovery articles could include members of the additional cohort. The new
exclusions apply when predicting cities for that cohort and projecting V for
both cohorts.

The [output digest](outputs.sha256) covers every decision before scoring.
`nonlocal_hit` concerns the conditional individual events in the first table.
`six` is the number of fully matching people, and `up` and `down` count gains
and losses of the combined rule against each row. The audit traces the spelling
of each projected name to its first recorded source page.
