# Do the same positions preserve the same claim?

[Similarity from Symbols](../../../symbols.md) gives three different reasons why
words might seem similar. A writer might recover a familiar spelling. It might
find a position that a word can occupy. It might also get the intended Meaning
right. The following three tests try to separate these successes.

This plan precedes inspection of the
[paired passages](../../corpus/simple/plan.md) or any outputs. Use `calibrate`
and `dev` only to check feasibility, choose the declared comparisons and verify
procedures. Record any adjustments separately before opening the held-out
material. Keep the original `test` and the supplementary `reserve` distinct. Use
no results from these readings to select or alter a writer. The readers never
supply training or candidate text.

## What the reader sees

Use agents as readers, in fresh sessions with only the rubric, their individual
anonymous packet and a request for tabular responses. Give no method names, page
IDs, links, split, dates of the exports, assignment, hints about frequencies or
other outcomes. Lowercase by Unicode case folding, retain the original token
positions and punctuation spacing. No outside lookup. An agent can still
remember a passage. Readers likely share biases and are not representative of
human readers. Agreement is a check on how well the question can be answered
with the instructions, not independent replication by different populations.

In each view, assign **two** readers to each distinct displayed option on an
article. Never give a reader two options for that article or two views. If
multiple methods supply identical displayed material, use one pair of ratings
for all. Use disjoint reader sessions for every packet, including across panels.
The instructions and packet are the only extra material supplied, and each
reader writes only its own answer file. Reading text itself can suggest whether
it is copied or which article supplied it. Blinding the assignment cannot remove
these clues.

Use stable shuffled article order, assignments and opaque tickets derived from
the study and case identifiers, never output quality. Keep the assignment table
and text under `tmp/symbols/simple/reading/`. Record file digests and individual
coded ratings separately. Verify the complete set of tickets, one rating per
assignment, the grouping of duplicate outputs and all code ranges before
decoding. Ask a reader to correct a malformed row using the same packet. Record
disagreement, including inconclusive judgments, without adjudicating it.

## A different description of the same subject

Use the [alignment](../align/) Simple to ordinary search and the two
[relationship](relation.md) questions. Look at openings where the final hidden
search and a hidden unordered count of shared spellings choose **different**
ordinary paragraphs, both outside the subject's verified pair. Both must offer a
candidate. This holds the subject query and the failure to recover its
counterpart fixed. Also show the true paired article. All three options retain
their original positions. A shared item ID supplies an external check on what
the subject is. It cannot promise that either passage states a particular fact.

Use both title cohorts, keeping their counts separate. Take up to 64 articles
with equal titles and 32 with different titles, in stable shuffled order.
Require at least four retained tokens in each of the four displays including the
query. Exclude duplicate full or restricted displays among the three
alternatives. Require unique articles throughout the sample, including wrong
candidates and repeated displayed material. Require the query page to pass the
[exact repetition screen](../../corpus/simple/plan.md). Keep tied choices,
recording their frequency. Score the original held-out test. If fewer than 48
articles are eligible, add a separately reported reserve panel with the same
rule. Do not replace or pool the original sample.

- One view shows the first 96 positions on each side. Another shows only the
  Masses visible to the restricted search. In the latter, suppress the first
  four spellings wherever they occur in that opening. Keep only originally
  lowercase alphabetic tokens at the remaining positions. Preserve every gap.
  This can leave some identifying details visible and withhold others.
- The principal comparison is how often **both** readers see the same particular
  kind of subject in the two incorrect choices, with all positions shown. Also
  record same referent, clear difference and insufficient evidence. Check how
  much survives in the restricted view. Compare all these rates with the actual
  paired page. Report the cases with equal numbers of distinct shared visible
  spellings and the cases with unique votes.
- Check the contribution of order on the same texts. Find the maximum number of
  distinct spellings that agree under a single displacement between the two
  restricted rows, and separately under reflection. Align all occurrences in
  this diagnostic, including repeated ones. Compare wins, ties and losses
  against the paired judgments. The search has several other criteria, so a
  difference between writers alone cannot isolate this effect.

## A continuation with different wording

Use [free writing](../write/) for at most 36 new positions, with the ordinary
lead available as a source for the writing methods that use it. At **Start**
there is no Simple prefix. At **eight** the first eight Simple positions are
supplied. The writer must then live with its own decisions. Compare the
principal paired writer, its unpaired base, direct copying, the Simple-only
writer and the actual Simple continuation. All five task labels stay hidden.
Exactly 36 tokens count as a limit. A shorter reply must stop explicitly or
abstain. A writer that passes gets no credit.

Use the equal-title test cohort. Require the same exact repetition screen, an
ordinary lead of at most 192 positions with at least eight alphabetic tokens,
and at least one actual token left after the cut. Score the two cuts separately.
Sample two groups.

1. Allocate articles to Start or eight by an independent hash before checking
   availability. Take up to **32** per cut in shuffled order. Keep all eligible
   methods, including abstentions. This group estimates the results on the
   specified openings regardless of how often methods agree.
2. Among the remaining articles, take up to **32** per cut where paired and base
   give different visible replies including their stop and both answer. Take
   eight first and keep only one cut per article. This enriches cases in which
   we can distinguish methods. If fewer than 16 such cases at either cut, repeat
   this disagreement selection independently in reserve. Keep the groups and
   cuts separate.

Give independent readers two different tasks.

- [Flow](flow.md) sees only the visible Simple opening, continuation and stop.
  It scores local fluency separately from whether the continuation expresses a
  plausible sense. Agreement with the source cannot influence this score through
  the display.
- [Grounding](grounding.md) sees the same text plus the ordinary source. A
  statement can be true yet unsupported here. Record a new supported claim, a
  new unsupported assertion and a direct conflict independently. Compare
  readability only for shared content. An informative continuation can include a
  mistake. An empty reply can avoid unsupported claims.

The main comparison is paired against base on disagreements, asking how often
**both** grounding readers find at least one new supported claim and no
unsupported or conflicting claim. Report the two directions of change and all
ties. Separately count both flow readers accepting the writing without repair,
both panels accepting it, direct conflicts, unsupported claims, and agreement
about easier wording. Keep the denominator visible even for readability, where a
badly grounded method might have very little comparable text. Score exact author
matches, complete copying from the source, and nonidentical continuations
separately. The author is a comparator, not an assumption that the two
introductions agree.

## Same numbers, different positions

Use a [narrower check](number.md) where the reader knows exactly which fact to
assess. Find two distinct four-digit Masses (`x` and `y`), each occurring
exactly once in the ordinary introduction. The initial Simple text contains `x`.
Take its first occurrence no later than position 36, with neither value in the
Simple prefix. Restrict to ordinary introductions of at most 192 positions. Keep
one case per article. Examine whether both spellings were previously observed at
the proposed position relative to the same two immediate neighbors in Simple
training. Record the simpler one-sided observations too.

For each Simple opening, cross **two** values in the marked position with
**three** ordinary paragraphs.

| Source shown to a reader                | Put x in the marked position | Put y there        |
| --------------------------------------- | ---------------------------- | ------------------ |
| Author's account                        | original                     | substitute         |
| Exchange the positions of x and y       | retain the spelling          | follow move        |
| Withhold both values at their positions | unresolved control           | unresolved control |

Use the source as given, even when it conflicts with remembered knowledge. The
first two sources have identical spellings and totals. They differ only in
position. Seeing `y` in the ordinary passage cannot on its own show which date
goes with which event. Withholding both gives a check on unsupported answers. A
second mention or other clue could still leave the result knowable. An exchange
can alter chronology or yield implausible prose. These are controlled local
edits, without any claim that an altered passage states real facts.

Generate six blinded judgments per article per reader pair, with a distinct
reader for each alternative. Show up to eight following positions to
disambiguate the Simple use, clipping before either tested value occurs again.
Prefer the cases with both local training witnesses, then one-sided witnesses,
then the rest, in stable shuffled order within a level. Take up to 48
equal-title test articles. If fewer than 32, use an additional separate reserve
panel of up to 48. Require the same exact repetition screen. Keep these
questions separate from the free-writing readings. Reader sessions never carry
across.

Count both readers supporting the original proposal, moving that support when
the source changes and withholding the claim with both values missing. Also
check the crossed errors, the conditional result where both support the
original, and agreement in every arm. Do not treat a control as correct merely
because the role is intended. Check all eligible openings separately with signed
placement, mirrored and simple spelling or ordinal controls. Give the free
writer the Simple opening ending just before `x` and, where possible, the
opening ending three positions earlier. Check interventions with the same two
ordinary paragraphs and without providing a list of candidate values. These are
targeted cases. No reader supplies evidence to a writer. They do not affect the
ordinary writing study above.

## Interpretation and checks

Retain both readers' marginal distributions, exact category agreement and
agreement on affirmative decisions. For the latter count twice the number of
joint affirmatives divided by the total affirmative judgments. With no positive
judgments leave it undefined. Count strict paired gains, losses and ties per
article, with identical-text ties separate. The unit is an article, never an
individual judgment. Give the raw rates and checks on repeated material. State
any departures from this plan, and distinguish the selected opportunities, known
corresponding articles, comprehension from visible words, recognition of the
same referent, recovery of wording and factual accuracy in the world.
