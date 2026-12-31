# Can a different origin tell us what comes next?

This study uses [Similarity from Symbols](../../../symbols.md), especially
alignment by Mobility, changing the origin and the reciprocal process for
learning. We start without Meaning labels. All evidence comes from case-folded
Masses, the positions of those Masses in paragraphs, and repetition across
articles. A _partner_ means a candidate for a similar use of a Mass. A
successful transfer would give evidence for one use in one setting. It would
leave open whether the two words name the same thing.

We wrote this plan after using the small [pilot](../files.md) to test the
mechanism, before seeing full development results. The pilot compared one shared
position on each side with more stringent repeated agreements. Results were
sensitive to how many articles supplied the observations. We will retain
negative controls and test sensitivity to the number of observations. We can use
development to choose a writing rule. We will fix it before the separate test.

## Openings

Let the opening end in `P x`, and let `u` be the last Mass in `P`. All of the
following decisions can use just this opening and the unlabelled training text.

1. Require alphabetic `x` with 4 to 4,095 observed occurrences. This provides a
   repeatable population of infrequent words. Four is the minimum that could
   supply two different articles in each of two halves of the corpus.
2. In the main comparison, `u x` has never occurred in training. The effective
   literal ending at the current cut is just `x`. As a separate check, use
   openings with a longest observed ending of exactly two positions.
3. Choose the longest ending `P` at the previous cut shared by at least three
   training articles. Keep lengths of at least three Masses with at most 256
   occurrences, using the [literal witnesses](../files.md). Each occurrence
   supplies `P y f ...`. If `P` ends the paragraph there is no `y`. End
   **after** `y` is a real candidate for `f`. Because `P x` has never occurred,
   every donor has a different `y`.
4. Compare a literal writer starting at `x` with the donor pool and with
   restrictions on that pool. All donor methods see exactly the same earlier
   words. A gain over the literal writer alone could just reflect that earlier
   wording.

## Evidence for a partner

Split **training** articles into even and odd ordinals. A donor in one half must
learn all its alignments from the other half. This holds for every donor
individually. An article can contribute different evidence for a different
donor. Also measure each direction separately.

For each alphabetic spelling seen at least four times, observe the first
occurrence per article. Keep a deterministic reservoir of at most 32 such
articles per half. At writing time exclude settings with immediate predecessor
`u`. The common donor **pool** needs at least two remaining articles for `x` and
two for `y` in the evidence half. Additional controls take 8 and 16 positions
drawn from the same sample before exclusions, using a separate deterministic
priority per position. This changes the evidence available for a partner and
leaves the literal counts and earlier occurrences fixed.

- A shared column is an equal Mass at an equal signed distance. Inspect the
  first two positions in each direction. Start and End can be observed once.
  Positions beyond them are absent.
- A **two-sided** witness consists of a row of `x` and one of `y` with at least
  one shared column on each side. For instance they might agree at −2 and +1. A
  **repeated** alignment requires two such pairs with different rows on both
  sides. The shared Masses may recur. Distinct articles within each spelling do
  not guarantee four different articles across the two spellings.
- Test the same amount of donor evidence by taking as many occurrences per half
  as the alignment admitted, either earliest in the training text or nearest in
  total frequency to `x`, comparing the smaller count divided by the larger.
  Also reflect `y` about its origin or rotate its right sides by one row. The
  latter keeps every one-column count.
- To check direct overlap with the proposed `f`, try dropping all witness pairs
  with `f` at +1 in either row. Separately check whether the candidate's next
  word `g` in `y f g` also occupies +2 around `x` elsewhere. Use −2 as a
  direction control.

## A second change of origin

Check **all** training occurrences of `x` to separate previously observed `x f`
from a genuinely new placement of `f`.

For a new placement, take a word `z` actually observed after `x` in its sampled
rows. Ask whether `z` and `f` also have a repeated two-sided alignment. For this
check exclude **every** occurrence immediately after `x` or `y` from both
spellings' samples. The two alignments can share articles, but the transfer
occurrence itself is in the opposite half. Check both stages together and each
one separately.

The control called `admitted` requires enough articles to run this check for at
least one `z`. It includes only unseen pairs with an alphabetic proposed `f`.
Compare against donors with `x` aligned to `y` only, `z` aligned to `f` only,
both alignments, and the second alignment reflected. With the first alignment
held fixed, match the number of donors per half admitted by the second
alignment. Take the earliest sites or those with the most common `f` in all of
training.

## Decisions and checks

Vote once per admitted donor occurrence. Compare the most frequent continuation
as a unit with successive votes by column, retaining only rows agreeing with
each selected Mass. Resolve a tie by earliest training position. For familiar
placements also count pairs of observations of `x f` and `P y f` as in
[the earlier transfer study](../../bridges/prefix/README.md). Compare that count
with and without the repeated alignment. Every donor answer is witnessed after a
`y`. Even a new `x f` cannot establish the ability to write six words whose
combination has never been seen.

Report coverage, candidate availability, exact first positions, authentic
alphabetic words, and exact longer runs. Measure both improvements and losses on
the same openings. Also check directions across articles, clear paragraphs using
[the overlap check](../overlap/plan.md), and cases with an actual alternative.
Count targets absent after `x` separately. These are diagnostic subsets computed
after writing. A writer cannot use the unseen target, its length, or the overlap
check. An exact hit is recovery of the author's Mass. An alternative ending can
be appropriate and still miss.

## Two follow-ups specified on the pilot

These follow-ups came after the initial pilot inspection and before the
full-size development ballots.

**Equal evidence at the first column.** On openings without an observed final
pair, keep every maximizer of the first-column count when the winner is tied.
Use either all eligible donors, pairs of direct and donor occurrences, donors
admitting a new follower comparison, or that last set with repeated `x`–`y`
alignment required. Order the tied alternatives by the number of their donors
having the hypothesized alignment, then by earliest source occurrence. Compare
high versus low support, earliest versus latest, commonness of the proposed word
and the corresponding disrupted alignments. Keep the later votes within the
original set of donors for the winning word. Where products tie, check whether
the factors also agree. Separately compare alphabetic choices no more than
twofold apart in total frequency. Report both the number of tied cuts and how
many the new ranking actually distinguishes.

**Can a changed word make a new six?** The donor ballots above can only return a
run which occurred somewhere. The second change of origin also gives two related
positions `z` and `f`. For the winning transferred continuation `f g ...`, try
`z g ...` after `x`. Hold the donor and the entire tail fixed. Choose among the
aligned options by the number of observed `x z`, earliest sampled `x z` in a
tie. Compare the same count among all eligible alternatives, the earliest
equally many by source position, a reflected compatibility check, and simply
pasting in the literal first choice. Check whether requiring `g` at +1 in the
other `z` contexts helps, and separately whether alignment remains after
removing rows with `g` at +1. Search every actual six-position proposal in
training with [the independent scanner](../overlap/run.py). A new sequence can
still be a poor answer.

## Controls added after source review

Before examining full development results we added comparisons that preserve the
product ballot and change only the evidence for alignment. Apply each disruption
to the known-placement pool and count the original pairs of occurrences. For the
size controls retain the same number of known-placement donors per half. Check
both directions of transfer separately.

We also check an additional property of an already chosen reciprocal proposal.
Could **four different spellings** justify the two alignments? Could **ten
different articles** support that same choice? This needs a distinct article for
each of the four rows of each alignment, one for the observed `x z` and one for
the donor `P y f`. Search all possible `z` in the original sample. This
diagnostic can tell us when completely separate witnesses exist. The original
selection still had access to overlapping evidence.

## Do the two sides need to occur together?

The rotation control keeps every signed position and count of other Masses
**relative to `y`** in this sample. It also keeps the left and right halves
intact within themselves. It changes which left and right halves occur on the
same row. A change in performance here would tell us about keeping the paper's
original row arrangement in addition to these particular sets of positions. It
cannot by itself distinguish joint evidence from a complete matrix over **all**
origins, since the relationships of two words on opposite sides can change.

Compare the ordinary and disrupted ballots across the entire common donor
population, giving both the same fallback. In particular, keep the cuts where
only the disruption can supply the requested match. Also report cuts where both
can answer. Inspect sensitivity to repeating a given last word or final pair,
and the range of results from dropping any one article or last spelling.
