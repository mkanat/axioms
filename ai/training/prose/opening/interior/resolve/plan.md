# What if we keep the literal continuation on a tie?

The [first paragraph transfer](../plan.md) asks if Tie improves on Edge's
earliest contributor. The denominator there fixes the decision to replace One
with the two-ended comparison. The
[development diagnostic](../sensitivity/dev-measure.txt) found a serious
limitation. On 252,909 active ties with six positions left, keeping One would
have recovered 1,829 exact sixes, compared to 980 for Edge and 1,303 for Tie.
The gain over Edge can therefore coexist with a loss against the original
procedure that both replace.

This exploratory check follows that discovery. It specifies the methods before
the new test. The 2023 pages were studied previously and are a retrospective
comparison. All knowledge used to write is already available at the cut. No
changed threshold, new training statistic or fitted parameter enters the
decision.

## Keep One when the evidence is unresolved

Compare the continuous suffix and the two-ended alignment as Collections of
observations of the same next six positions. Each gives a whole continuation
through the next six positions or earlier End. A tie at this level requires two
**different proposals** with equal highest support. This differs from a tie on
the very first word or ambiguity at some later step after fixing the first. For
the alignment, returns of X retain their position symbols until the vote is
over.

- Use the original Edge everywhere except [active ties](../plan.md). These have
  both a tied earlier choice **and** a nonempty interval J. Preserve other ties,
  sole winners and the earlier decision whether to use the two-ended alignment
  at all. This isolates exactly the set where the transfer can intervene, before
  needing any continuation words.
- The primary comparison keeps One on all active ties. Compare to the original
  Edge, the transferred Tie and the all-literal writer on the entire set of
  opportunities. Call this fallback `keep`.
- When **both** comparisons have an unresolved tie, try the original Tie,
  keeping One on all other active ties. The same condition gives controls using
  Edge or the unpositioned and reversed comparisons. This is a separate
  secondary question. Measure these directly against `keep` and each other.

## Diagnostics and checks

Report exact six positions, first positions including End, two and three real
positions, and agreement through any earlier End. Keep gains, losses, article
signs, first active opportunity per article, overlap screens and paragraph
location for the new transfer. Distinguish ties in One, sole sites of One and
multiple sites with a unique winner. Also distinguish one versus several votes
per leading alignment, a repeated X, L exceeding W and a common right anchor C
covering the whole of W. These distinctions are descriptions of the visible
evidence.

Verify sparse overrides with the common scorer on all 2026 cuts. Also compare
the same decisions on the existing 2023 active ties and check the earlier
development reconstruction against the transported version. Any additional
procedure using the **sets** of co-leaders in the two observations will be a
separate experiment.
