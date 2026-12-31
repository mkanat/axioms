# What stays attached to a moving participant?

[Return to the participant experiment](README.md)

The [first reading](README.md#blind-construction-test) exposed two distinct
errors. One was a change of meaning _outside_ the exchanged interval. The other
was the possibility of exchanging the ends _without_ inserting anything.

**Outside the interval.** In
[Wikipedia contributors, page 56275576](https://en.wikipedia.org/?curid=56275576),
“In June 2017, Ward was released by Brighton and signed with Woking.” became “In
June 2017, Brighton released Ward and signed with Woking.” The interval gives
the release to the right party. Now it looks as though Brighton signed with
Woking. Checking only the immediately adjacent position let `and` through. That
Mass occurred after both arrangements in training.

**Inside the interval.** For
[Wikipedia contributors, page 38237696](https://en.wikipedia.org/?curid=38237696),
“Harald married Ulla Bohr.” became “Ulla Bohr was married by Harald.” The new
wording can make Harald the officiant. Both readers instead accepted “Ulla Bohr
married Harald.” Eighteen of the 24 Structured inputs supported only by the
final letters in the first panel used `married`. Seventeen of those 18 joint
changes read naturally to both readers. None preserved the assertion by their
judgment.

## Test two hypotheses on new examples

This [follow-up](scope.py) is exploratory. Its definitions came **after** the
first results. It excludes all pages, Tatoeba groups and case-folded input
sentences from the earlier panel and allows one input per new page or group. Use
the same hash order and earliest 24 per stratum, or all if fewer. The old
requirements on the left endpoint, both outside neighbors, novelty and sentence
length still apply. Eight new AI readers used the
[same rubric](README.md#blind-construction-test) on two edits per input, always
separating the edits across different pairs of readers. Exact agreement was
512/538.

### A short outside margin

Call the right margin _compact_ if just the terminal mark remains, or if at most
four tokens remain including that mark and the first such token was the **same**
right neighbor in a paired training example before and after the exchange. This
uses the paper's change of origin to the sentence end and a second alignment on
the interval boundary. Four tokens was our choice.

Structured uses all middles independently observed in both positions, including
directly paired ones. Tatoeba here tests the harder spelling extension, omitting
middles that qualify for the unmarked exchange experiment below. Counts show
joint edits accepted by both readers for preserving the assertion. The control
exchanging just the two ends scored **zero** throughout this table.

| Source and direction | Compact pool | Preserved | Remaining pool | Preserved |
| -------------------- | -----------: | --------: | -------------: | --------: |
| Structured, expand   |           53 |     13/24 |            332 |      9/24 |
| Structured, shorten  |           25 |     16/24 |             37 |      8/24 |
| Tatoeba, expand      |          103 |     21/24 |             97 |     10/24 |

A short margin was safer even though five compact Structured inputs were too
incomplete for at least one reader to grade the joint edit. It reduces coverage
and changes the mix of middles. These are differences between samples, with no
estimate of what would happen if we shortened the _same_ sentences.

### Do the two names have interchangeable positions?

WikiText supplies both `X M Y` and `Y M X` for 141 distinct middle Masses at
least once. Even `defeated` has 86 unordered pairs in both orders. The same two
competitors can win different matches.

Test the possibility of a **plain** exchange for middles with the learned final
letters, at least one unmarked reversal and **no** observed `X was M by Y`
anywhere in the extracted WikiText intervals. All eight qualifying middles
appear below. Of the Structured test examples remaining after the first panel,
sample 9/9 compact and 24/25 others. Tatoeba supplies two of each. To reduce the
dominance of `married`, also take up to 24 per middle from the Structured
training split. Its positions played no part in the WikiText count. It had
supplied exploratory transfer evidence, so keep these additional readings
distinct from the original test. The final two columns count preserved edits
among the total inputs.

| Middle        | Wiki pairs reversing | Additional Structured sample / pool | Total inputs | Joint | Ends alone |
| ------------- | -------------------: | ----------------------------------: | -----------: | ----: | ---------: |
| `married`     |                    3 |                            24/5,224 |           54 |     0 |         20 |
| `faced`       |                    3 |                              24/128 |           27 |     4 |         17 |
| `toured`      |                    4 |                              24/151 |           26 |     0 |          0 |
| `pushed`      |                    1 |                                 7/7 |            9 |     6 |          0 |
| `ended`       |                    1 |                                 7/7 |            7 |     2 |          0 |
| `outnumbered` |                    1 |                                 2/2 |            2 |     0 |          0 |
| `kicked`      |                    1 |                                 0/0 |            0 |     — |          — |
| `outgained`   |                    1 |                                 0/0 |            0 |     — |          — |
| Total         |                   15 |                            88/5,519 |          125 |    12 |         37 |

The additional Structured readings alone account for 10 joint successes and 23
plain successes. On just the new **test** inputs, Structured gives 0/33 joint
and 12/33 plain, Tatoeba 2/4 for each. In the pooled compact group the counts
are 3/29 and 19/29. Among the remainder they are 9/96 and 18/96. Names, events
and wording can recur. For instance three of the `faced` examples use the same
ending about a final game. Some single initials and truncated names received
credit despite the source limitation.

**A further observation after grading.** For each of the 15 WikiText pairs,
compare the two orientations in different paragraphs. Count consecutive
identical exterior Masses extending left or right, taking the longest on either
side over every pair of observations. `faced` reaches five, four and one tokens
on its three pairs. This counts punctuation, including the WikiText `@-@` token.
`married` reaches five, one and zero. The best for `toured` is two. `outgained`
and `outnumbered` reach one. The remaining three middles have both orientations
only within a single paragraph. Thus the two middles with all 37 successes have
unusually long repeated contexts here. An independent test would need new
middles. These widths were examined **after** seeing the readers' choices.

The two quoted Wikipedia examples and their edits are from the
[Structured snapshot](../corpus/README.md), under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Punctuation
spacing has been normalized.
