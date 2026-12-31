# How much depends on a space or a mistaken sign?

[Overview](README.md) · [Questions and controls](uncertainty_plan.md) ·
[Word division](spaces.md) · [Matched English](size.md)

**The recorded gaps are predictable from the signs. What the gaps signify is
still open.** A copying mistake on a folio, a transcription choice and a valid
form that occurs only once can all leave a position without a second witness. We
measured how sensitive the tests are to those observations. We have no reference
that would tell us which readings to correct.

## How many one-sign words depend on uncertain spaces?

On the main reading each comma in the transcription is a space. Join only these
uncertain gaps and leave the signs in place. Follow each sign by its offset from
the beginning of the line.

| Where a single EVA unit stood alone         | Occurrences |
| ------------------------------------------- | ----------: |
| Still isolated after joining uncertain gaps |         434 |
| Lost its left boundary only                 |         153 |
| Lost its right boundary only                |         409 |
| Lost both boundaries                        |         125 |
| Total on the main reading                   |       1,121 |

Thus **687 of 1,121** depended on an uncertain gap. Among 1,950 internal gaps
touching a one-sign word, 763 (39.1%) were uncertain. Of 28,989 gaps between
longer words, 1,700 (5.9%) were uncertain. Each gap counts once. The 1,121
include four isolated `?` placeholders. There are still 139 single-sign
occurrences on 132 lines free of the marked uncertainties, including both `s`
and `y` on f27r.10.

```text
qotchey shes s y chy tchey dy
```

A blanket rule against one-sign words makes that division impossible. The
earlier
[gain on complete lines](spaces.md#what-if-we-apply-the-restriction-to-every-line)
partly reflects the number of alternative divisions such words allow.
[Counts](results/singletons.tsv) · [Offset check](uncertainty.py)

## Does the stream itself suggest where spaces will fall?

Erase **all** word spaces in the training and test lines. Apply the
[existing space finder](../../wordspaces/README.md) to lowercase ASCII letters.
This projection loses a few tokens and leaves 30,926 internal gaps on the split
reading. Only line boundaries are supplied.

At each possible gap, align runs of letters on both sides and count how many
different neighbors can go there. Take all local peaks of the first alignment,
with no minimum width. No recorded gap is used to choose among the peaks. The
program proposes many more cuts than the transcription has.

For the control, keep every letter in its original position. Put the same word
lengths in every possible order within each line and compute the average number
of proposed cuts that coincide with those boundaries. Repeat holding the first
and last lengths fixed.

| Training and test condition                           | Proposed cuts | Matches with recorded gaps | Expected with lengths rearranged | Expected with both ends fixed |
| ----------------------------------------------------- | ------------: | -------------------------: | -------------------------------: | ----------------------------: |
| Main reading                                          |        58,609 |                     25,422 |                           11,184 |                        15,149 |
| Same predictions, uncertain spaces joined             |        58,609 |                     23,885 |                           10,428 |                        14,512 |
| Main reading, only lines free of marked uncertainties |        23,243 |                      9,667 |                            4,209 |                         5,961 |
| Main reading, shuffled training letters               |        57,572 |                     11,626 |                           10,287 |                        10,696 |
| Matched English, range over five samples              | 54,268–56,501 |              24,441–24,779 |                    11,237–11,307 |                 15,044–15,205 |

On the main reading, **82.2% of recorded gaps were found**, and **43.4% of
proposed cuts were recorded gaps**. The fixed-end expectation was exceeded on
3,684 lines, missed on 60 and equaled on 386. The engine found 83.9% of gaps
shared by both readings and 62.4% of disputed gaps. The effects also held when
all of quire M or T was withheld.

These results are consistent with several functions of a gap, including
divisions within larger units or writing conventions related to the surrounding
signs. The control tests whether rearranging the same lengths would do as well.
It cannot tell us the intended linguistic unit.

The [calculation](gaps.py) counts subsets of lengths by size and sum. In a
uniform order, every subset of `k` of the `n` lengths is equally likely to be
the first `k`. A prefix sum gives a cut, so summing over proper nonempty
prefixes gives the expected matches. Repeated lengths retain their
multiplicities.
[Results including original settings and controls](results/gaps.tsv)

## Is the whole-word test rejecting lines for a single mistake?

Here training **does** retain its word divisions. Require every pair of
positions, including Start and End, to have a witness at that distance on other
folios. Only two of the main 4,045 lines of three or more words passed. We gave
each of the 4,043 rejected lines the benefit of every alternative in each row
below. The rows overlap.

| Alternative on one rejected line                              | Additional lines passing |
| ------------------------------------------------------------- | -----------------------: |
| Replace any one word by any training word                     |                       47 |
| Only one such replacement exists                              |                        1 |
| Insert one space                                              |                        1 |
| Delete one space                                              |                        0 |
| Move one gap within the two words beside it                   |                        0 |
| Put the spaces anywhere, keeping the word count               |                        0 |
| Put the spaces anywhere, allowing any count of at least three |                        3 |
| Any division or one word replacement, tried separately        |                       49 |

For example, `daiin chol oldaiin` on f54v.16 failed. Both `daiin chol ol daiin`
and `daiin chol o l daiin` passed. A match to a position matrix supplies no
independent reason to change the transcription. The three successes from free
spacing were all lines of three or four recorded words.

Holding the word count fixed, a single replacement can help only if **all**
missing pairs touch the same word. This was true on just 47 rejected lines, and
each had some replacement. On all 2,680 lines of at least eight words, neither a
single replacement nor unrestricted test spacing sufficed. The same test on
English allowed a replacement on 99–119 rejected lines per sample and a
different spacing on zero.

This exposes a limitation of requiring witnesses for every word pair. It leaves
open wrong or inconsistent training divisions, missing or extra words, multiple
changes and an entirely different choice of units.
[Exhaustive search](uncertainty.py) · [All panels](results/uncertainty.tsv)

## Could we recognize an actual substitution?

Use EVA signs throughout, removing spaces on both sides. Take the same 4,045
held lines. For each rule, start with the lines that already pass. Change one
internal sign at a deterministic position to a different sign sampled by its
training count. The test receives neither the position nor the original sign. A
rejection detects the change. Try every possible one-sign substitution anywhere
on the altered line and count how often the original is the only admitted
result.

| Evidence required             | Originally passed | Change detected | Position uniquely located | Original uniquely recovered |
| ----------------------------- | ----------------: | --------------: | ------------------------: | --------------------------: |
| Every signed position         |             3,449 |             664 |                        66 |                           0 |
| Also every consecutive triple |             3,088 |           1,911 |                       282 |                          21 |

The second test detected 61.9% of these changes but uniquely recovered only
0.68% of originals. On matched English it detected 43.0–45.9% and uniquely
recovered 1–3 originals per sample. The two rules start from different sets of
admitted lines. A random substitution can be very different from a plausible
copying mistake.

Of the 957 Voynich lines that originally failed the second check, 700 could be
made to pass by changing one sign. Just **three** had a single such alternative.
Even those three could be valid as written. [Substitution test](mistakes.py) ·
[Detection and alternatives](results/mistakes.tsv)

## Could one training folio account for the evidence?

Remove any one training folio and ask which strings still pass in every case.
Equivalently, every required relationship must have witnesses on at least two
different training folios. We count the connected foldout as one source.
Multiple occurrences on one source count only once.

| Held material                            | Original pass count | Still passes after any one source is removed |
| ---------------------------------------- | ------------------: | -------------------------------------------: |
| New spellings, out of 5,204              |               4,773 |                                        4,550 |
| Same, also requiring consecutive triples |               4,326 |                                        3,860 |
| Unspaced lines of signs, out of 4,045    |               3,449 |                                        3,156 |
| Same, also requiring consecutive triples |               3,088 |                                        2,642 |
| Whole words forming lines, out of 4,045  |                   2 |                                            0 |

Thus much of the evidence within spellings survives the loss of any one folio.
Each of the two whole lines relies on at least one placement that occurred on
just one source. The tests measure admission only. They make no claim that the
rankings, or a particular derivation, would stay the same. A convention or error
repeated across sources can also survive. [Source counts](witnesses.py) ·
[All readings and English](results/witnesses.tsv) ·
[Run the experiments](reproduce.md)
