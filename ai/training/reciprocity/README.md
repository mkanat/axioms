# Can a tentative Meaning teach new Mobility?

[Similarity from Symbols](../../symbols.md) proposes a loop from Mass to
Mobility to Meaning and back to Mobility. Pairs found on the first recursive
pass gained more literal evidence of shared positions than matched alternatives.
In a [larger check on 2.38 billion tokens](scale.md), counting shared positions
directly recovered about half of this advantage and most of it for later passes.
Much of the small gain in sentence completion also appeared when we simply added
more pairs with similar amounts of evidence.

## One example from Brown

1. `himself` and `themselves` each occupy both `concerned _ with` and
   `committed _ to`. Propose a link between them.
2. `allow` and `permit` share `to _ use`. Aligning the two linked origins also
   brings `not allow themselves` alongside `not permit himself`. This supplies
   the second piece of evidence to link `allow` and `permit`.
3. Training contains `allow you to` and zero examples of `permit you`. Aligning
   on `allow` makes `you` a candidate in `permit _ to`. The held-out text
   contains `permit you to`.

This puts the source word among the candidates. With the overlap requirement
below, two of the 15 matched alternatives also pass.

The same operation can transfer the wrong word. Linking `Monday` and `Saturday`
lets us align `Monday morning .` with `Saturday evening .`. Both time words also
occur in `Wednesday _ ,`. From `the following morning` we can then propose
`the following evening`, which occurs in the test text. From `morning mail and`
the same link proposes `evening mail and` where the source actually reads
`evening tired and`. These are selected examples of the position test below.

## The rule

Case-fold the training sentences, keep punctuation, and record both signed
immediate neighbors and whole witnessed rows `L x R`. A frame `L _ R` has
ordered endpoints, with `x` at +1 from `L` and −1 from `R`. Seeing each endpoint
separately leaves the joint row unconfirmed.

The paper supplies the alignment operations. These are experimental choices for
turning them into a rule.

- Call a frame **narrow** if the endpoints are distinct and at most five
  different masses occupy the slot. Use only narrow frames when deriving links.
  Count every occupant toward the five. Only alphabetic masses can become
  partners.
- In pass 1, link two masses if both fill each of two frames with no endpoint in
  common. Keep these links symmetric. Two links in succession do not imply a
  third.
- In each later pass, still require a literal shared frame. For the second
  frame, allow **one endpoint** to change to a partner discovered in the
  preceding pass. All endpoints of this alignment must be distinct from those of
  the first frame. Keep the original observations unchanged. Every link has a
  finite explanation terminating in pass 1. Stop when a pass adds nothing.
- Also test an **overlap requirement**. For each mass list its distinct signed
  columns `(origin, ±1)`. Require the common columns to cover at least one
  eighth of each list. This limits links from very common words to words with
  few observations. I explored this requirement and alternatives on Brown
  development data and kept the rules fixed for both tests. No dictionary,
  grammatical labels or initial links enter the procedure.

“Unrestricted” below means that the two frames suffice without this extra
overlap requirement.

| Training set | Overlap required | Pairs sharing a literal frame | New links by pass                     | Final links |
| ------------ | ---------------- | ----------------------------: | ------------------------------------- | ----------: |
| Brown        | No               |                        69,973 | 5,040 + 16,858 + 3,414 + 272 + 22 + 1 |      25,607 |
| Brown        | Yes              |                        18,568 | 1,315 + 2,184 + 278 + 11 + 1          |       3,789 |
| Books        | No               |                        57,395 | 6,383 + 17,502 + 2,818 + 197 + 12 + 1 |      26,913 |
| Books        | Yes              |                        17,695 | 2,387 + 3,599 + 431 + 26 + 3 + 1      |       6,447 |

## Does a proposed link acquire literal evidence?

This follow-up was designed after seeing the position and completion results.
Take a link added in pass 2. Keep one originally shared frame. Does a disjoint
second frame now contain both masses literally when we inspect training and
held-out text together? Both frames must still have at most five occupants. The
stricter **fresh** check requires both occupants in the second frame to be
witnessed in the held-out text itself. These checks never change the links.

For comparison, draw equally many pairs from the candidates still eligible after
pass 1. Match the exact number of shared literal frames and the two word counts
in bands 1, 2–3, 4–7, and so on. The stronger control additionally matches the
numbers of common left and right origins separately in the same bands. The
expected count is the sum over groups of the number drawn times the group's
corroborated fraction. All columns below count pairs.

| Test  | Overlap required | Added in pass 2 | Corroborated | Expected | Stronger control | Fresh | Stronger control for fresh |
| ----- | ---------------- | --------------: | -----------: | -------: | ---------------: | ----: | -------------------------: |
| Brown | No               |          16,858 |          870 |   745.17 |           801.45 |   113 |                     106.65 |
| Brown | Yes              |           2,184 |          147 |   117.99 |           129.21 |    17 |                      16.22 |
| Books | No               |          17,502 |          979 |   856.90 |           920.77 |   184 |                     174.49 |
| Books | Yes              |           3,599 |          256 |   216.83 |           234.87 |    45 |                      42.00 |

The excess is modest and concentrated in completing a partially observed second
frame. Of the unrestricted links added after pass 2, only 31/3,709 in Brown and
28/3,028 in Books gained literal support, versus 28.85 and 23.44 expected under
the stronger control after removing pass 2's choices. Absence of corroboration
in a finite sample leaves a hypothesis open.

## Does the effect survive a change of corpus?

This exploratory check uses the training texts of the two corpora separately.
Take pass-2 links whose two masses also occur in the other corpus. Look there
for a disjoint narrow frame filled by both words. Require **neither** word to
have filled that frame in the source corpus. Judge each frame's width in the
corpus where it supplied its evidence.

Repeat the stronger comparison above, also matching each word's count band in
the other corpus. In some groups the procedure chose every candidate and the
control must make the same choices. Remove those groups from both observed and
expected counts. This leaves the comparable subset below.

| Source → other | Overlap required | Pass-2 links in both vocabularies | Comparable | New shared frame | Expected |
| -------------- | ---------------- | --------------------------------: | ---------: | ---------------: | -------: |
| Brown → Books  | No               |                            15,657 |      8,203 |              729 |   638.69 |
| Brown → Books  | Yes              |                             2,087 |      1,207 |              188 |   145.46 |
| Books → Brown  | No               |                            16,788 |      7,822 |              449 |   404.24 |
| Books → Brown  | Yes              |                             3,514 |      1,688 |              107 |    97.09 |

Pass 2 picked out pairs with a modest excess of genuinely new shared rows in
both directions. The comparison uses counts in the other corpus for evaluation
only. These two directions share the same texts.

## Can we predict a new position?

For each distinct held-out triple with an alphabetic middle and three known
masses, exclude triples observed in training. Match every remaining source word
against all other alphabetic training words in its count band with an unseen
triple. Match the presence or absence of each signed neighbor separately. Keep
cases with an alternative and at least one known side. The source and its
alternatives therefore pass or fail each of the two signed position checks
together.

| Test  | Distinct triples | Unknown mass | Seen triple | Neither side | No alternative | One side known | Both known |
| ----- | ---------------: | -----------: | ----------: | -----------: | -------------: | -------------: | ---------: |
| Brown |           86,825 |        8,872 |      15,935 |       11,998 |          8,547 |         27,348 |     14,125 |
| Books |           80,741 |        4,718 |      23,273 |        6,227 |          6,374 |         22,233 |     17,916 |

Align on a linked partner of either origin, holding the other fixed. Admit any
filler seen in the aligned row, regardless of the row's width. Each cell shows
**source admitted / average fraction of alternatives admitted**, in percent. An
alternative can be good English. This test measures selectivity for the source
text. The count band uses the answer only to construct the comparison.

| Test  | Overlap required | One side, pass 1 | One side, final | Both sides, pass 1 | Both sides, final |
| ----- | ---------------- | ---------------: | --------------: | -----------------: | ----------------: |
| Brown | No               |    19.70 / 12.98 |   30.73 / 21.06 |      71.53 / 56.45 |     82.47 / 69.66 |
| Brown | Yes              |      8.49 / 4.15 |    10.45 / 4.76 |      47.75 / 30.06 |     53.54 / 33.97 |
| Books | No               |    27.24 / 17.28 |   40.75 / 26.76 |      80.39 / 64.95 |     88.88 / 76.94 |
| Books | Yes              |     15.04 / 7.46 |    19.03 / 8.96 |      63.89 / 43.32 |     70.74 / 49.05 |

When both sides were known, unrestricted recursion **reduced** the gap in both
corpora. Requiring overlap improved the gap but admitted fewer source words. We
can also change the middle mass to a partner while holding both origins fixed.
Allowing either route with overlap on Brown raised 53.54 / 33.97 to 60.20 /
43.42. This also lost selectivity.

For a control, keep every pass-1 link. Fill the remaining places by the matched
draw above using word counts and literal frame counts. A draw can retain
recursive links. The three fixed draws changed 6,421–6,435 of 20,567
unrestricted Brown additions. Average the three results. For Brown with overlap
and both sides known, this yields 53.22 / 33.97. Books yields 70.44 / 48.93. The
additional evidence from recursion had little impact once many different pairs
could propose the same filler.

## Can we choose a word?

Use all the shared one-blank cases. Pick alphabetic fillers with the highest
observed count in the joint frame. If none exists, require both signed columns
and maximize the smaller of the two counts. Abstain if this also fails. To break
ties, prefer the word supported by more distinct single substitutions of an
origin or the middle. Give a correct answer in a remaining tie of size `k`
credit `1/k`. Unknown answers and abstentions receive zero.

| Test  | Cases | Answered | Direct ties | Unknown answer |  Direct |  Pass 1 |  Pass 2 |   Final | Matched draws, mean |
| ----- | ----: | -------: | ----------: | -------------: | ------: | ------: | ------: | ------: | ------------------: |
| Brown | 4,908 |    4,300 |       1,100 |            176 | 16.361% | 16.759% | 16.902% | 16.956% |             16.873% |
| Books | 3,983 |    3,728 |         746 |             94 | 19.979% | 20.433% | 20.459% | 20.471% |             20.465% |

The table uses unrestricted links. With overlap, final scores were 16.768% and
20.238%, versus matched draws of 16.775% and 20.287%. The first pass explains
most of the tie-breaking improvement. These small differences are descriptive.
The samples share words, origins and documents.

**Can transfer rescue an abstention?** In an exploratory check, try the filler
supported by the most distinct substitutions of an origin when the direct rule
fails. For comparison, take the highest single-side observation count on exactly
those cases. Use the same fractional tie rule. Unrestricted final links offered
a word on 73 of 608 Brown abstentions and earned 2.33 correct answers against
11.25 for the single-side rule. On Books they covered 28 of 255 abstentions and
both methods earned 2. The evidence for using links to break ties is stronger
than for relying on them to fill an unsupported slot.

## What does a link say about Meaning?

Even a correct position prediction can pass through a poor Meaning guess. In
Brown, pass 4 links `boy` and `house` through `remained` and `stayed`. This
transfers `a rich boy` to the attested `a rich house`, and `the whipping boy` to
`the whipping house` where the source has `the buck house`.

A tentative link can connect similar concepts, grammatical substitutes, or
opposites. On the exploratory [Meaning probes](../meaning/README.md), the final
unrestricted Brown links join 13/64 intended same-kind pairs and 2/128 cross
pairs. For near synonyms it is 6/64 and 2/128. In the opposite-pole test it is
6/64 and 14/128. Books likewise gives 13/64 and 2/128 for same-kind pairs and
6/64 and 16/128 for the opposite-pole test. The denominator counts each pair on
each probe, including those without evidence. The links support a prediction
about where a Mass can go. They leave the direction of a contrast unresolved.

## Reproduce

After the [shared preparation](../README.md), run from the repository root.

```bash
python3 -m unittest ai.training.reciprocity.test_run
python3 -m ai.training.reciprocity.run brown test
python3 -m ai.training.reciprocity.run books test
python3 -m ai.training.reciprocity.run brown cross
python3 -m ai.training.reciprocity.run books cross
python3 -m ai.training.reciprocity.run brown test --trace allow permit
```

Use `dev` in place of `test` for development results. The trace prints the pair,
the common frame and the two second frames in pair order, then follows their
changed endpoint to its own evidence.
