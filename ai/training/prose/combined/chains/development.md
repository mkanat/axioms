# What we learned on development

These results concern the [English Wikipedia comparison](../../../corpus/links/)
and all 34,488,176 nonempty paragraph openings in its development articles.
Several individual decisions were chosen on development. This is where we formed
the further questions about which placements mattered, how often to ask again
and what choices could possibly achieve. The [table guide](tables.md) explains
the counts.

## Staying with the author

The [main comparison](plan.md) uses the whole direct article answer and the
original combined whole answer. Both take up to six positions before asking
again. The clear subset removes paragraphs present in training and those with a
training passage of 32 positions. Count hits where at least h real Masses
remain, including punctuation. Every row of the
[table of runs](results/dev/runs.tsv) is a separate question.

|   h |  Available |   Article |  Combined | Available clear | Article clear | Combined clear |
| --: | ---------: | --------: | --------: | --------------: | ------------: | -------------: |
|   1 | 33,994,099 | 9,429,858 | 9,766,804 |      31,565,950 |     7,626,298 |      7,941,924 |
|   2 | 33,503,871 | 4,554,708 | 4,756,546 |      31,115,506 |     2,954,737 |      3,135,253 |
|   3 | 33,017,790 | 3,181,898 | 3,315,615 |      30,665,257 |     1,691,356 |      1,805,203 |
|   6 | 31,573,483 | 1,964,019 | 2,035,155 |      29,320,240 |       692,186 |        746,355 |
|  12 | 28,781,457 | 1,178,845 | 1,208,880 |      26,700,094 |       198,112 |        215,698 |
|  18 | 26,141,692 |   844,479 |   859,992 |      24,209,791 |        61,529 |         67,170 |
|  24 | 23,675,690 |   647,781 |   657,000 |      21,881,884 |        17,635 |         18,584 |
|  36 | 19,293,586 |   420,216 |   423,835 |      17,754,453 |         6,263 |          5,185 |
|  60 | 12,521,837 |   205,151 |   205,929 |      11,422,273 |         2,149 |          1,489 |
| 120 |  3,997,108 |    44,071 |    44,289 |       3,570,514 |           346 |            150 |

At twelve positions the combined rule raised exact recovery from 4.096% to
4.200%. It [gained 53,663 and lost 23,628](results/dev/paired.tsv). There were
9,266 articles with more successes and 3,497 with fewer. Removing the ten
largest positive article contributions left a net gain of 29,061. The clear
group gained 28,216 and lost 10,630. By 36 the **clear** group favored direct
article alignment.

The 1,208,880 successes at twelve include at most 146,348 disjoint intervals.
Using a predetermined phase for disjoint **opportunities**, the combined writer
gave 100,640 correct twelves out of 2,398,630, compared with 98,132 for article.
Taking only the first eligible opening per article gave 63 versus 62 in 67,296.
A passage can be far easier once the article has supplied more than its first
word.

## Which choice helped at twelve?

The four columns below all count twelve real matches against the same 28,781,457
openings. The number after each proposal is the stride.

| Writer                      |   Whole 6 |   Whole 1 |  Column 6 |  Column 1 |
| --------------------------- | --------: | --------: | --------: | --------: |
| One                         | 1,147,471 | 1,145,657 | 1,143,266 | 1,143,266 |
| Strong literal              | 1,152,570 | 1,150,183 | 1,123,421 | 1,125,548 |
| Direct article              | 1,178,845 | 1,176,648 | 1,175,806 | 1,175,806 |
| Direct, checking repetition | 1,178,850 | 1,176,650 | 1,175,808 | 1,175,802 |
| Combined                    | 1,208,880 | 1,191,117 | 1,155,577 | 1,166,293 |

The result depended on which ballot was taken. The combined whole proposal at
stride six gained 77,539 and lost 21,229 against the strong literal choice.
Checking immediate repeats in the direct article writer gained only five and
lost none. By column at stride one, switching from direct article to combined
gained 51,411 yet lost 60,924. Comparing just the combined choices at stride
one, changing from whole to column gained 25,183 and lost 50,007.

For One and direct article by column the exact equality at both strides holds at
**every** opening, for both the length of agreement and the kind of stop. The
[projection argument](history.md) explains why. A single check on repetition can
break this property, as seen in six lost twelves on one article after reopening
the guarded column answer.

## Earlier agreement changes what can follow

Of the openings with at least twelve positions left, 1,810,268 matched the first
six from the combined writer. The next six matched in 66.8% of **that selected
group**. We can use the same 1,810,268 openings to ask
[which decision to use next](results/dev/reopen.tsv).

| Second choice                       | Exact through twelve | Gained by switching | Lost by switching |
| ----------------------------------- | -------------------: | ------------------: | ----------------: |
| Combined whole, six at a time       |            1,208,880 |                   — |                 — |
| Combined whole, one at a time       |            1,198,690 |               3,237 |            13,427 |
| Combined column, six at a time      |            1,190,923 |              10,332 |            28,289 |
| Article whole, six at a time        |            1,200,802 |               9,881 |            17,959 |
| Strong literal whole, six at a time |            1,171,104 |               7,765 |            45,541 |
| One whole, six at a time            |            1,168,614 |              10,011 |            50,277 |

Switching in the other direction after six correct article positions gave
1,183,739 twelves. In that case the first six succeeded 1,748,460 times, so the
conditional comparison has a different denominator.

## When to stop

For the combined rule alone, the answer giving the most individual next
positions also gave fewer exact twelves. The
[ending distribution](results/dev/ends.tsv) shows how much it matters to require
an actual End. “Through 12” credits a correct shorter ending or twelve real
positions. “Complete” requires End even if hundreds of positions remain.

| Combined proposal | Stride | Next including End |  Real six | Real twelve | Through 12 |  Complete |
| ----------------- | -----: | -----------------: | --------: | ----------: | ---------: | --------: |
| Whole             |      6 |         10,147,283 | 2,035,155 |   1,208,880 |  2,199,235 | 1,482,370 |
| Whole             |      1 |         10,147,283 | 1,989,695 |   1,191,117 |  2,200,716 | 1,497,376 |
| Column            |      6 |         11,792,324 | 1,923,306 |   1,155,577 |  2,069,324 | 1,388,594 |
| Column            |      1 |         11,792,324 | 1,954,280 |   1,166,293 |  2,126,261 | 1,439,273 |

Of 1,482,370 complete endings under whole at stride six, 380,479 needed only an
immediate End and 492,015 needed twelve or more real positions. At 1,356,501
openings the first error was stopping early. At 324,929 it was missing End.
Reopening every Mass increased complete endings by 15,006 while losing 17,763
real twelves. One reason to investigate changing commitments came from
[the first place those paths diverged](results/dev/revision.tsv). When a
committed article answer gave way to the literal fallback there, reopening
gained 23 and lost 4,923 real twelves. The same kinds of decisions gained 11,698
and lost 3,359 complete endings.

There were [138 actual immediate repeats](results/dev/echo.tsv) of the preceding
six positions in 29,237,202 openings with enough text on both sides. Of 6,988
direct article proposals of that repeat on these openings, 37 were correct. The
combined writer offered it 110 times there and was right 26 times. Repetition
can be the correct continuation. Suppressing it can also change which origins
are available later.

## How much did the opening already supply?

Among the 1,208,880 correct twelves,
[1,202,825 were available intact](results/dev/exposure.tsv) in training or the
original opening, including earlier paragraphs. There were **6,055** successes
among 26,674,847 openings where the author gave a twelve absent as a unit, about
0.023%. Direct article evidence gave five, explainable by overlapping
repetition. The [6,055 successes](results/dev/absence.tsv) cover 1,308 articles
with 1,512 disjoint intervals. They included 5,735 where some six was new, 1,353
with a new internal pair and 540 where every Mass was alphabetic. A continuation
can have all three properties.

A [new spelling](results/dev/words.tsv) appeared somewhere in 670,578 eligible
twelves. Of these, 127,617 had all unfamiliar spellings already supplied and the
combined writer got 700 right. No writer recovered any of the 542,961 twelves
containing a spelling missing from every available source.

## What the maxima represent

The [longest precise matches](results/dev/longest.tsv) need inspection. Here are
four cases for the original combined whole rule at stride six. The lengths
include all positions, including residual markup.

| Filter           | Length |    Request | What was in the paragraph                                                                                                |
| ---------------- | -----: | ---------: | ------------------------------------------------------------------------------------------------------------------------ |
| Any              |  1,360 |  9,240,220 | Structured records in a [list of UK Acts](https://en.wikipedia.org/w/index.php?oldid=1260738915)                         |
| Clear            |    198 |  5,859,603 | A formula in [Information field theory](https://en.wikipedia.org/w/index.php?oldid=1335854426)                           |
| Absent as a unit |    239 |  3,634,510 | An account of the armament of [USS Richmond](https://en.wikipedia.org/w/index.php?oldid=1327122244), correct through End |
| Clear and absent |     71 | 15,087,121 | A description of a provincial office in [Governor of Kastamonu](https://en.wikipedia.org/w/index.php?oldid=1340703414)   |

The references identify revisions by Wikipedia contributors,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We read the
article descriptions after scoring. Even a passage absent as a unit can reuse a
familiar account with the subject changed.

## Why we checked changes of width

The small rehearsal supplied an instructive case. Request 2,758 concerned the
[18th North Carolina Infantry Regiment](https://en.wikipedia.org/w/index.php?oldid=1196639619).
The training site for One at position 307,842 was in the account of the
[18th Virginia Infantry Regiment](https://en.wikipedia.org/w/index.php?oldid=1272103598).
Both articles are by Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

The combined writer used the state already supplied in the opening. At the
second decision the ordinary literal choice sufficed. The resulting twelve
agreed with the author. The first Mass and final nine also agreed with the
eleven from One's original training site. Replacing **one** state name with
another changed the length from one Mass to two. No change of a single Mass at a
fixed length would explain this result.

At a cut one position earlier the combined writer supplied a different army and
failed on the very first word. The two successful starts actually covered
overlapping portions of the same passage. [Inspect them locally](reproduce.md)
with the rehearsal option. In this example the unchanged left flank within the
twelve had just one Mass, which also explains the two controls in
[the interval test](interval.md). This rehearsal used just the first 6,000
training articles. Its scores are separate from the full comparison.
