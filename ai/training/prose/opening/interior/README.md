# Can an earlier position change a continuation?

Replacing an earlier `Ohio` changes whether the writer supplies a school name at
the sixth position of its reply. A second `Ohio` remains visible. The two
competing proposals still have seven votes each. Each leading donor still shares
the same words with the prompt as before. What changes is whether **one
occurrence** lines up with the comma that precedes it. The
[single-position check](sensitivity/README.md) traces that decision and one
where the same mechanism hurts.

The [paper](../../../../symbols.md#3-changing-the-origin) suggests changing the
origin when comparing sequences of symbols. Here we use positions inside the
part of a paragraph left over after matching its two ends. We can also test this
on a [live opening](live/README.md) with four small text files.

## From Mass to a choice of positions

The [2023 comparison](../../../recurrence/interior/README.md) used English
Wikipedia introductions. Transfer the same decision to first and later
paragraphs. A paragraph is a Collection and may span several sentences. The
[2026 training set](../../../corpus/links/README.md) contains 3,391,170,214 real
positions in 48,642,388 paragraphs. The author provides a prefix only. A Mass is
a case-folded token, including punctuation. The writer can stop at the end of a
paragraph, called End.

1. [One](../../literal/plan.md) takes the longest continuous suffix seen in
   training, width W. It counts possible continuations through six positions or
   an earlier End. Take the most frequent whole reply.
2. [Edge](../plan.md) matches a visible opening `X P` to training openings
   `Y P′` by both ends of P and P′. Where a training continuation repeats Y, its
   proposal can repeat X instead. These positions of X enter the vote before
   spelling them out. Take the two-ended choice when it matches more than W
   positions or its winning reply repeats X. Otherwise keep One. Both methods
   break a tie by the earliest contributor.
3. From P protect **all** positions covered by either matching end in any
   retained observation, plus the final W. Remove the same widths from each P′.
   Call the remaining intervals J and J′. An **active tie** requires that Edge
   used the alignment, different complete proposals tied for the lead, and J is
   nonempty.
4. On active ties only, try aligning J and J′ at each shared Mass. Count
   matching positions at that signed displacement. Keep sites contributing to a
   leading proposal with the greatest such count S. For equal S use the greater
   then the smaller of the agreement counts at the old left and right origins.
   Recount votes for whole proposals on the surviving sites. Resolve any
   remaining tie by earliest contributor. This is **Tie**.

This tests the effect of interior positions after the original observations have
been selected. The [plan](plan.md) fixed the decision and controls before the
full paragraph comparison. These rankings and thresholds are experimental
choices. The two Wikipedia snapshots contain overlapping articles, so this is a
check within one genre and source.

## Development

Of 34,488,176 cuts, **273,078** were active ties with 16,674,961 retained
training sites. The main endpoint requires six ordinary positions remaining.
Among the 252,909 active ties satisfying this, only 3,670 offered the author's
six anywhere in the retained pool and 2,967 offered them among co-leaders. The
[fallback check](resolve/README.md) exposes why this matters.

| Exact six on development                              |  Available |      Edge |       Tie | Gained | Lost |
| ----------------------------------------------------- | ---------: | --------: | --------: | -----: | ---: |
| All cuts                                              | 31,573,483 | 1,893,930 | 1,894,253 |    594 |  271 |
| Active ties                                           |    252,909 |       980 |     1,303 |    594 |  271 |
| First active tie per article                          |     35,009 |       295 |       326 |     88 |   57 |
| First paragraph, active ties                          |     69,486 |       616 |       790 |    329 |  155 |
| Later paragraphs, active ties                         |    183,423 |       364 |       513 |    265 |  116 |
| Exclude shared paragraphs and runs of 32, active ties |    247,873 |       799 |     1,086 |    518 |  231 |
| Author's six absent from training, active ties        |    187,446 |       104 |       114 |     40 |   30 |

The full comparison starts with 1,889,376 exact sixes from One. Tie adds about
**0.001 percentage points** to Edge. Of 164,059 changed six-position replies,
163,194 exchange one miss for another. Net article scores favor Tie on 415
articles and Edge on 185. Overlapping cuts, repeated wording and related
articles limit comparisons of individual cases. First opportunities are chosen
before checking remaining length.

| Choice on the same active ties                      | Next position including End, of 273,078 | Exact six, of 252,909 |
| --------------------------------------------------- | --------------------------------------: | --------------------: |
| Edge                                                |                                  64,205 |                   980 |
| Nearest length                                      |                                  65,619 |                 1,194 |
| Shared Masses with multiplicity, ignoring positions |                                  65,310 |                 1,258 |
| Reverse J′ during comparison                        |                                  64,838 |                 1,175 |
| Better of the old origins                           |                                  65,653 |                 1,193 |
| S alone                                             |                                  65,930 |                 1,290 |
| Tie                                                 |                                  66,211 |                 1,303 |
| Shared Masses then nearest length                   |                                  65,893 |                 1,327 |
| Then S and better old origin                        |                                  65,884 |                 1,329 |
| Support for successive columns among co-leaders     |                                  76,157 |                 1,020 |
| Column support then Tie                             |                                  76,696 |                 1,201 |

Against shared Masses alone Tie gained 239 and lost 194. Against reversal it
gained 384 and lost 256. Yet favoring the greatest number of shared Masses and
then the nearest length already exceeded Tie. Adding the first two positional
tests after those controls changed 846 six-position answers and gained just two.
On the 157,579 selected cases where S was at least two and exceeded both old
origins, Tie gave 447 exact sixes, Edge 296, shared Masses 414 and reversal 365.
This subset depends on the selected witness. The evidence for order depends
strongly on which other choices are fixed.

## What can be done with this information?

- [Change one occurrence](sensitivity/README.md) while the competing votes,
  their shared spellings and both old origin counts remain fixed.
- [Ask which writer is uncertain](resolve/README.md). On these development ties
  keeping One gets more exact sixes than resolving Edge with Tie. The comparison
  changes when **both** votes tie.
- [Compare the sets of possible continuations](mutual/README.md), then
  [repeat that comparison](mutual/columns/README.md) one position at a time.
- [Generate from a prefix](live/README.md) and compare
  [how long to keep a proposed continuation](live/rollout/README.md).
- [Check reference agreement](meaning/README.md) at the same written Mass using
  editorial links for evaluation only.

See [reproduction](reproduce.md), [development counts](dev-report.txt) and the
[independent replay](dev-audit.txt). A changed continuation demonstrates use of
a position. Even exact agreement with one author's text cannot establish a
particular Meaning or a general permission to move the word.
