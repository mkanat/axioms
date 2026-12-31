# Can a new heading become an origin?

There was **one** test article where the writer started from just the lead,
produced four correct short paragraphs in order, and included a short line
absent from the training pairs. This follow-up came after inspecting the main
results. It shows a possibility and its present limits.

In [Jojo Addiction](https://en.wikipedia.org/?curid=51240112), the opening
begins `The Jojo Addiction is`. The inferred initial interval skips The and ends
before is. Its last token is Addiction. Here is the
[free continuation](roll.py), feeding back the proposed short lines and giving
the writer no intervening text.

| Place | Matching lead cue | Winning form or spelling | Support among continuations | Rendered line          |
| ----: | ----------------- | ------------------------ | --------------------------: | ---------------------- |
|     1 | paraglider that   | Design and development   |                  114 of 163 | Design and development |
|     2 | was designed      | Operational history      |                  261 of 483 | Operational history    |
|     3 | paraglider that   | `@-1 =S`                 |                    10 of 19 | Addiction S            |
|     4 | designed and      | `@-1 =M`                 |                    35 of 37 | Addiction M            |
|     5 | that was          | `@-1 =L`                 |                    76 of 76 | Addiction L            |

The author used the first four in that order. Recall that the task skips other
lines between qualifying pairs. The actual next raw line after the second pair
was **Variants**. It was followed by another short line, so it did not begin a
pair. The main literal writer proposed Variants there and would have been right
in the raw paragraph test.

Neither Addiction S nor Addiction M occurred anywhere within a training
paragraph, ignoring case. Their forms did. After writing the third line, the
writer could recognize its own output as a last token of the initial interval
followed by S. The same arrangement on other pages supplied evidence for M in
the next line.

At the fifth step the actual sequence **ends**. A separate binary decision also
incorrectly favored continuing (69 of 69 observations). A unanimous continuation
column gave a convincing pattern for L without establishing that this particular
article included such a model.

## Making forms

In the original writer, each short answer was one observed Mass. Now
[record](lines.cpp) four more ways to represent its tokens. A repeated word can
point to its first occurrence in the visible lead, to a position back from the
[inferred interval's end](body.md), to a position in the preceding recognized
heading, or to the preceding heading first and then the full lead. All remaining
words stay literal. Count a form once per training page for eligibility, still
requiring 32 pages. The four inventories have 16,782, 17,086, 16,469 and 16,286
forms respectively. The 17,006 literal headings remain available for comparison.

First keep the **previous origin literal** and vary only how the answer is
represented. The [same columns](lines.py) are used for all alternatives. As a
control, shift each indicated position by one with wraparound within its own
interval. The last row lets the five representations compete by the same share,
support and cue order, favoring literal in a tie.

| Representation     |  Exact | With shifted pointers | Empty | Exact outside literal inventory | Exact absent as a training pair heading |
| ------------------ | -----: | --------------------: | ----: | ------------------------------: | --------------------------------------: |
| Literal            | 24,477 |                24,477 |     5 |                               0 |                                       0 |
| Whole lead         | 23,959 |                23,718 |    26 |                               4 |                                       1 |
| Inferred end       | 24,437 |                24,337 |    43 |                               1 |                                       1 |
| Previous line      | 24,328 |                21,405 | 8,170 |                              16 |                                       0 |
| Previous then lead | 23,903 |                20,801 | 8,342 |                              20 |                                       1 |
| Competition        | 24,485 |                24,464 | 1,168 |                              20 |                                       1 |

Of 124,207 targets, 81,591 were in the literal inventory, 15,873 occurred on
fewer than 32 training pages as qualifying short lines and 26,743 were absent as
such lines. Empty substitutions count as misses. In particular, a form selected
from the pool of later places can require a previous heading whose spelling is
unavailable to the writer. The one new success in several rows is the same
Addiction S. On development, each of the two lead-based methods got six
previously absent headings.

## Changing the origin as well

Next [encode the previous short line](origin.py) by its matching lead positions,
and [recount](origin.cpp) the alignments on this form. This uses the actual
previous spelling even when it has no ID in the original alphabet. The previous
spelling still comes entirely before the requested answer. Take the first
occurrence of each recognized form per page as before. Score both literal and
movable replies. This comparison supplies the actual previous short line at each
opening.

| Lead reference    | Both literal | Move answer only | Move origin only | Move both | Of those, absent as training pair heading |
| ----------------- | -----------: | ---------------: | ---------------: | --------: | ----------------------------------------: |
| Absolute position |       24,477 |           23,959 |           24,030 |    23,619 |                                         5 |
| Inferred end      |       24,477 |           24,437 |           24,438 |    24,408 |                                         8 |

The inferred end gained recognition at 265 continuations with an unknown
previous line. Hits rose from 9 to 25 there, including seven new headings. But
at 196 other openings the changed origin lost a previously recognized line. Hits
on that group fell from 45 to 8. Combining both changes **cost 69 hits
overall**.

Of the eight previously absent exact headings using the inferred end, four were
also missing anywhere within all training paragraphs, ignoring case. They
included two on the same paraglider page. All four introduced a word outside the
visible lead and previous heading, and passed the lead and long-paragraph
repetition check. The corresponding development counts were 22 absent as
qualifying headings and 15 absent anywhere.

Finally [generate from the lead alone](roll.py). At each step render the new
short line and then find its form again. Count an exact prefix only when every
line up to that point matches. There is no supplied next line or long paragraph.
We request continuations for four places, leaving stopping separate.

| Required exact prefix | Eligible pages | Literal | Inferred end for origin and answer |
| --------------------- | -------------: | ------: | ---------------------------------: |
| First                 |         35,565 |  10,622 |                             10,608 |
| First two             |         24,166 |   2,056 |                              2,037 |
| First three           |         16,342 |     515 |                                506 |
| First four            |         10,921 |     136 |                                134 |

The original literal approach still got more complete prefixes right at every
depth. A transfer to a new spelling can be real and also very rare.
[Run the example and the complete replay.](run.md)
