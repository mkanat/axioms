# Can a pair of placements teach another pair?

Exploratory follow-up to [reciprocity](../../reciprocity.md), written before
scoring. Its earlier checks on these texts are known. Use
[alignment by Mobility](../../../../../symbols.md#alignment-by-mobility), taking
**both** immediate neighbors of the same interior occurrence as the position.
Test whether very stable proposed relationships among the neighbors let us
recognize further relationships among the centers. These are tentative
similarities of Meaning at most.

## Evidence

Use every [shared fold](../corpus.py). For held fold H, use the next two folds
cyclically as A1 and A2, the next as B and the last as C. Split B by alternating
documents in hash order. Keep foldouts together. No row crosses a document, line
or sentence boundary. No artificial edges. Work with distinct frames (left,
right) per center, preserving order. Restrict to different neighbors so two
copies of one Mass cannot serve as the two witnesses.

Take the 512 most frequent centers with four or more distinct frames in each
study group (A, B or C), breaking frequency ties alphabetically. For each
candidate pair, compare the number of common frames divided by the size of their
union. A link usable for transfer requires a **unique mutual first choice** in
both disjoint halves and the union, using the same candidate list. In each check
require at least two shared frames, varying on both sides. Test uniqueness
against every competitor, including ones failing that support test. Never break
a tie to obtain a link.

1. Learn links in A using only literal frames.
2. In B compare the same placements literally and allowing neighbors paired in A
   to align. Exclude A participants as centers. Qualify B links separately under
   the same stringent rule for literal and aligned evidence.
3. In C compare literal evidence, A alone, A plus literal B links and A plus
   aligned B links. Thus we can distinguish another independent source from a
   difference specifically due to transfer. Exclude all participants as centers
   in all methods at that stage. Never learn from a test case or apply a rule to
   the data licensing it.

Count literal matches first. Within each class of interchangeable frames match
remaining frames one to one, preferring a single changed neighbor. Count
separately matches requiring **two different** links. Compare against allowing
only one changed neighbor. Also exchange the lower-frequency endpoints of link
pairs cyclically in frequency order within each source, retaining participants.
If there is only one link leave it fixed and disclose that the control is
uninformative. Do not transfer control links as evidence for any new links.

## Checks

For each center X, compare Y and Z from the same stage. Use every unordered
choice with equal frequency bins for Y and Z (powers of two in the stage's text)
and equal numbers of matching initial and final signs with X. Check

- whether X and one alternative share an immediate signed position in H that
  **neither** had anywhere in training. Require all three in H, match Y and Z
  also by held count bin. Absence means no confirmation.
- on English, whether X and one alternative share a noun sense or immediate
  parent in [the previous examiner](../../similarity.py), then repeat with first
  senses. Require all three entries. No dictionary information in learning.

Only discordant labels give a choice. Compare all methods on the same choices
with half credit for ties, no other fallback. Include the fraction of shared
single signed neighbors as a comparator. Record gains and losses, separating new
decisions, withdrawals and reversals. Count comparisons once per stage, exam and
fold, with no extra credit for repeated occurrences or derivations. Report
actual numbers changed, link retention and support, and variation among the five
disjoint excerpt samples. Full Brown overlaps those samples and the two Voynich
readings overlap. Even separated questions can share symbols and training data.

The main comparison is A against literal in B. Look for an improvement also over
exchanged partners and consistency across disjoint samples. Ask separately
whether allowing two substitutions helps beyond one, and whether aligned B links
improve on literal B links in C. Treat fewer than 100 changed choices or fewer
than five distinct transferred links across folds as case evidence only. No
claims of equivalence from null results. These tests check witnessed Mobility
and a spelling-level English proxy. They cannot establish validity of unseen
placements or identify which sense an occurrence expresses.

## Follow-ups after the Brown and Voynich runs

On full Brown, transfer beat literal joint positions on fresh contacts and the
broad noun check. Counting signed positions separately did better than either.
Few links changed in B. Repeat at scale on three book-disjoint PG-19 panels. Use
the first complete books in prepared training order to reach at least one
million alphabetic case-folded tokens each in A1, A2, B1, B2, C and H in turn.
Keep supplied paragraph rows, which can cross sentence boundaries. Use the same
512 limit, controls, checks and questions. Compare the direction of the effects
in each panel. Expect more licensed links and ask if links specific to the
second application now beat those obtained directly. This also changes the
corpus and row boundaries, so it cannot isolate text quantity.

In all sources check literal versus transfer in B also on ties of the separate
signed comparator alone. This measures what is gained by using joint evidence as
a tie breaker. Keep pooled and tie-only results separate.
