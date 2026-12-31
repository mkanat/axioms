# Two cities and two years in a single continuation

> Red Badgro was born in **Orillia in 1902 and died in Kent in 1998.**

The bold text is the generated continuation with punctuation spacing restored.
In the [source article](https://en.wikipedia.org/?curid=1785665), a shorter path
after `died in` led to **July**. Kent won when we used positions occupied by
other names in other articles. Both pairs of facts match
[the SABR register](../baseball/README.md), player ID `badgrre01`.

Starting with an article subject, we chose a recurring family of two-event
sentences from [the same English articles](../../corpus/articles/README.md). The
program completed 4,056 of 9,174 beginnings. **1,998 had both city names and
both years exactly right**. Stopping at the end of the first paragraph of each
subject's article gave 271 exact results. In 1,115 of the 1,998 successes,
neither expected name even occurs in the lead.

A simpler control helps interpret the improvement. It matters that another
capitalized run follows the comma. Requiring evidence for **which** name follows
did little here. The control that drops the identity check gave 2,004 correct.
Blindly carrying those positions back to more uses of the same spelling also
licensed many errors.

## How the sentence arose

We [froze the choices](plan.md) and [saved predictions](outputs.sha256) before
opening the scoring data. The new panel contains every eligible unique name in
the [2025 SABR Lahman release](https://sabr.org/lahman-database/) with birth and
death cities and years, complete first and last game dates, and death
through 2022. We kept people whose city labels coincide. We supplied the
ordinary playing name with boundaries. Title lookup matched 8,067 names, taking
the first match for three ambiguous spellings.

After [removing](discover.py) 8,070 more matching headings, 6,240,667 training
pages remained for discovery. The [earlier alignment](../README.md) still
selected the same four-digit positions, event words, short lines and immediate
predecessor. We started with a constrained family. Each sentence must begin with
a capitalized run and contain one or both event words. Each event must have a
name after the learned `in` and the corresponding year from the opening. We
treated the initial run, the names and years as variable Collections and counted
the remaining patterns by page.

| Most widely observed patterns            | Supporting articles |
| ---------------------------------------- | ------------------: |
| X was born in A in Y.                    |               4,478 |
| X died in B in Z.                        |               5,493 |
| X was born in A in Y and died in B in Z. |                  10 |
| X was born in Y in A and died in Z in B. |                   2 |

Single-event counts are for separate sentences. An initial `He` or `She` also
qualifies. The program takes the most widely observed two-event form with the
earlier role first. The words in the resulting prefix through `was born in`
select the same role as the explicit city request. The competing origin learned
for that position selects the second event. The marker at which to stop, and the
choice of this family of forms, matter. This is constrained composition.

## Changing the origin again

1. [Take all 2,996 distinct names](clauses.py) in the two answer positions of
   the three leading forms. These include countries, regions and other
   noncities. We use them as initial evidence for which names could occur here.
2. [Observe](pairs.py) capitalized runs U and V in the positions `in U k V` in
   the discovery articles. The intervening symbol k can vary. With U in the
   initial set, a comma occurs on 966,046 pages, followed by `and` on 184,787.
   The comma wins.
3. [Move to V](returning.py). Keep the 16,789 spellings appearing in V after at
   least two distinct initial names on at least two pages. In the new article, a
   possible U now has support if it is an initial name **or** is followed by a
   comma and one of these V spellings. This allows an entirely new U to qualify.
4. [Compare candidates](extend.py) within 24 positions of their word or number
   as before. Among supported names prefer the usual predecessor, then use the
   original order. When none have the new support, fall back to the original
   procedure. [Write the sentence](generate.py) until the first missing value.
   Also score each event as a separate request.
5. To test reciprocal use, [return from V to U](returning.py). Accept on two
   discovery pages a name observed before the comma with an accepted V. Let it
   occupy U elsewhere even when the rest of the pattern is absent. Repeat up to
   three times. These are comparisons to step four.

## What held up?

The [scoring pass](evaluate.py) compares the two complete city names after
tokenization and case folding, plus both years. The reference supplies those
four fields. The writer supplies the surrounding sentence, whose wording
receives no score. Every row uses the same 9,174 people. Missing answers fail.
“Complete” requires both names and both years, including when a wrong value was
supplied.

| Observations or intervention                                       | Exact cities of 18,348 | Both cities |  Complete | All four right |
| ------------------------------------------------------------------ | ---------------------: | ----------: | --------: | -------------: |
| Proposed procedure on first paragraph                              |                  1,414 |         292 |     2,454 |            271 |
| Keep the first paragraph, rotate bodies by length                  |                    961 |         111 |     2,472 |             33 |
| Earlier word alone for city choice                                 |                  5,299 |       1,680 |     2,205 |          1,634 |
| Earlier word and number procedure                                  |                  5,727 |       1,888 |     3,790 |          1,831 |
| Add new support but still require `in`                             |                  5,767 |       1,918 |     3,790 |          1,859 |
| **Proposed procedure**                                             |              **6,035** |   **2,060** | **4,056** |      **1,998** |
| Require the new support, no fallback                               |                  5,887 |       1,961 |     2,654 |          1,903 |
| Accept any capital run after the comma, keeping initial names      |                  6,042 |       2,066 |     4,100 |          2,004 |
| Rotate V by half the discovery observations, keeping initial names |                  6,041 |       2,064 |     4,056 |          2,002 |
| Comma and capital run alone, omit initial names                    |                  5,929 |       1,981 |     3,988 |          1,922 |
| Start instead with names following `city of`                       |                  6,004 |       2,034 |     6,301 |          1,972 |
| Return to U once and reuse anywhere                                |                  5,868 |       1,938 |     6,995 |          1,880 |
| Return twice or three times                                        |                  5,870 |       1,938 |     6,996 |          1,880 |

The main result is 1,998/9,174 overall, 1,998/8,067 on matched titles, and
1,998/4,056 (49.3%) on complete sentences. Relative to using only the opening,
1,733 people gained a four-field match and six lost one. Relative to the earlier
full-article rule, the counts were 199 and 32. The lower-coverage rule without
fallback gave 1,903/2,654 (71.7%) on complete sentences. It retains all but 95
successes. Just five of 1,842 fallback city answers with only a number for local
evidence were correct.

For the 7,291 people with different city labels, the program got 1,718 pairs of
cities and 1,668 sets of four fields right. Among 1,883 with matching labels, it
got 342 and 330. The latter can succeed without distinguishing the requested
places. The two years alone were exact for 6,562 people. Correcting the opening
estimates from the short lines gained 116 date pairs and lost 52.

## What do the controls establish?

The [position audit](audit.py) found both reference labels somewhere on 4,547
pages, including 771 leads. Both occurred as uppercase runs on 3,960, met the
event proximity requirement on 2,203 and had the new support on 2,023. The
strict procedure recovered 1,961 of these pairs.

The rotation keeps each V's frequency and every U position. The observed and
rotated lists differ in size, 16,789 and 28,365, with 11,234 common spellings.
But of 8,739 visits to candidates followed by a comma and capitalized run, these
lists accepted 7,895 and 7,901 respectively with **7,855 in common**. Only 22
chosen city strings changed. This test has little power to distinguish the
identities of frequent V occupants. Likewise, one return trip increased the
2,996 starting names to 74,411. It added many eligible answers while reducing
the number of four-field matches.

A loss illustrates the distinction. In
[Ed Bailey's article](https://en.wikipedia.org/?curid=1904655) the earlier rule
selected Strawberry Plains. The full procedure preferred Jefferson County
because Tennessee followed it after a comma. Both names describe a location, but
the latter is a region containing the requested place.

## What did the program actually write?

A [whole-corpus search](overlap.py) found none of the 4,056 complete sentences
intact in a training paragraph. Dropping the subject found one. The single match
also survived removal of `was born in` and was wrong. Of 1,998 sentences with
all four fields right, 208 had their birth clause starting at `was` somewhere in
training, 164 had their death clause starting at `died`, and 34 had both
separately. These counts test literal reuse. All selected names and dates came
from source positions. The reference and article collections may also share
factual sources.

We selected 40 people per outcome type by digest. Two agent readers in separate
contexts [judged each display](rubric.md) using the heading, lead, date evidence
and local passages. They saw no register answers or method labels. They agreed
on all three codes on 157 of 160 displays. This is a stratified diagnostic.

| Type                                  | People | Exact among all | Both readers find clear support for both events in 40 | Exact among 40 |
| ------------------------------------- | -----: | --------------: | ----------------------------------------------------: | -------------: |
| Unchanged complete                    |  3,445 |           1,799 |                                                    29 |             25 |
| Revised complete                      |    345 |             111 |                                                    13 |             14 |
| Earlier choices on that revised group |    345 |              32 |                                                     4 |              2 |
| Newly completed                       |    266 |              88 |                                                     9 |             12 |

Eleven four-field matches among the revised and newly completed samples lacked
unanimous explicit support. For
[Sammy Drake](https://en.wikipedia.org/?curid=28238629), the proposed birthplace
matched the record. The selected passage names a school there. The surrounding
words can license a name without warranting the assertion. See the
[reader procedure](read.py), [ratings](readings.tsv) and
[reproduction commands](../reproduce.md).
