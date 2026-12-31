# Can two uses be matched by what could replace a word?

Record of decisions before joining any predictions to the answers. This is one
test of [Alignment by Mobility](../../../symbols.md#alignment-by-mobility) and
[construction](../../../symbols.md#using-sentence-matrixes-to-construct-sentences).
In the paper, several known positions constrain which Masses can go in a gap.
Here we make that gap four times, always at the **same written word** X. Ask
which two gaps admit similar alternatives. The second question is whether that
comparison informs a choice of the word **after** X.

The [earlier study of linked readings](../../readings/protocol.md) looked for
training occurrences of X. This study excludes X from the alternative sets. It
can run even when **no training occurrence of X exists**. It uses a different
source of English, different external labels, and a two-way choice. We borrow
the six-position width and upper exposure limit from the earlier study. The pool
of eligible spellings and the degree of possible overlap were counted before
finalizing these checks. No answer rates were examined.

## A separate external check

Use the [English dictionary archive](../../corpus/entries/README.md) solely to
form and assess questions. Never learn positions, candidates or cue frequencies
from it. When producing comparisons, no definition, order in the entry, sense
number, part of speech, citation metadata or dictionary relation is available.

Choose two senses from a single entry with no external marker. Require different
nonempty lists of glosses. Each supplied passage has exactly one marked span,
matching the head spelling including case at exact token boundaries. Use the
[PG-19 token rule](../../corpus/pg19.py), including normalization of curved
single quotation marks. X is alphabetic and occurs just once after case folding.
Require at least four alphabetic tokens in the passage.

1. Prefer one usage example with no reference and one quotation with a reference
   under **each** sense. A passage labeled as an example need not be original.
2. If unavailable, take two examples per sense. Otherwise take two quotations
   per sense. Among quotations in a question, require all reference strings
   distinct after case folding and whitespace normalization. Different credits
   can still describe the same writer or book.
3. Require four distinct folded windows truncated to six tokens on each side of
   X. The [fixed draw](draw.py) uses separate SHA-256 orders for passages,
   senses, entries, presentation and the order within each pair. Take the first
   compatible choice by these orders and priorities. Once used, a folded X and
   the full folded passages are unavailable for later questions. There is one
   draw. No choice uses book evidence.
4. In a mixed question two examples are on one side and two quotations on the
   other. Choose which example goes with which quotation. Same-kind questions
   have the same two-by-two layout. Each side contains one use per sense. The
   [passage views](panels.py) separate the text from the two assignment keys,
   one for matching passages, one for completing prefixes.

The draw gives **1,251 mixed**, 215 examples-only and **4,250 quotations-only**
questions. Treat a question as one observation. Report all three groups
separately. Dictionary distinctions can be finer or coarser than readers'
judgments. These panels are deliberately selected for multiple senses with
substantial English material.

## Where the observations come from

Use all [PG-19 training books](../../corpus/README.md) remaining after the
[title screen](../opposites/screen.py), 28,390 books and 2,332,867,406 tokens. A
component is one paragraph. Count signed steps over every token, including
punctuation. Keep case-folded Masses. For every relevant pair observe the set

    M(U,R) = {i-j where U is at i and R at j in one paragraph}.

Only offsets 1 through 6 on either side are needed. Each position either
occurred or did not. Keep observations from the first 12,000 retained books
(978,706,955 tokens) apart from the remaining 16,390 in the corpus permutation.
The primary table takes their union. Also test the earlier books alone and the
intersection requiring the same signed observation in **both** collections. Use
the same full-training vocabulary in all three comparisons. The early result
measures position evidence holding that vocabulary fixed.

Take alphabetic alternatives R with 1,000 through 1,000,000 training
occurrences, inclusive. These bounds give **39,119** possibilities before
removing the central spelling and all visible words of each question. The lower
bound keeps exact tables within the memory budget and supplies many
opportunities to see each alternative move. We make no claim this is an optimal
range. A cue U is an alphabetic Mass at one through six positions from X,
observed 1 through 1,000,000 times in training. Drop a cue everywhere if it
occurs in more than one of the four visible windows, so literal matches cannot
directly determine the pairing. Preserve repeated positions in a single window.

## Match by changing the origin

Suppose U is at signed position i from X. Replace X by R. A single observation
licenses that position if **i belongs to M(U,R)** or equivalently if **−i
belongs to M(R,U)**. Form the set of alternatives satisfying each such position
and, for the main comparison, take the union S over a passage's visible cues.
This is deliberately permissive. Agreement with even one position is evidence to
compare. It does not show R could substitute in the whole sentence. X itself
never contributes.

For uses A and B compare the size of S(A) intersected with S(B) divided by the
size of their union. Give zero to an empty union. Sum the two fractions in each
assignment. Prefer the higher sum by exact rational arithmetic. Split credit
equally at ties. Chance is one half. No fitted scores enter the test.

Additional comparisons have the same offers and credit rule.

- Require two or more positions in a passage to admit R. Separately require all
  retained positions, giving no alternatives in a passage without cues. Report
  both the frequency of nonempty sets and their size.
- Replace each i by −i. Separately admit either direction at that distance, or
  any of the twelve signed positions. Check a version retaining shared cues.
- Compare just the smaller set size divided by the larger. Separately rotate one
  alternative set by one rank in training exposure order, wrapping around. Equal
  counts sort by book vocabulary ID. Average intersections across both choices
  of which set to rotate before dividing by the resulting union size. This
  preserves exact set sizes while usually matching similarly common
  alternatives.
- Compare visible alphabetic Masses themselves or their exact signed positions
  paired with those Masses. These controls retain shared cues and ignore the
  exposure limit. Compare the sets of occupied offsets alone and offsets paired
  with the number of decimal digits in cue exposure. These controls can reveal
  length, repeated text and word frequency effects.
- Repeat the main rule on the subset with no shared eligible cue to begin with
  and at least one cue in every passage. Also check where X is outside the
  training vocabulary or outside the allowed alternative range.

## A two-way continuation

When the two right-hand passages have **different alphabetic words immediately
following X**, offer those two words in alphabetical order. There are 2,647
questions before overlap checks. The predictor sees **only the five token
positions before X** in each of the four passages, X and these two offers. Hide
the rest, including the continuations of the reference passages. Remove the
offers from all cue and alternative sets. Recalculate cue eligibility and the
passage matching choice from those prefixes. No method can distinguish the two
continuations solely from observations of the identical final X.

For offer Y form T(Y) from alternatives R with **+1 in M(Y,R)**. Compare each
target prefix's S to T(Y) by the same fraction. Assign offers one to each target
with the higher sum as above. Compare the following choices.

- Each target's own score alone.
- Its inferred companion's score alone and the sum of own and companion scores.
  At a tie between companions split credit over their two resulting choices.
- At evaluation only, use the actual dictionary companion, the other companion
  and an even draw between the two. Save both possible outcomes before reading
  the key.
- Directly check the fraction of the target's cues with **i−1 in M(U,Y)**. This
  asks about the observed relation between the cue and the continuation itself.
  An empty list of cues gives zero.

All offers are tested even if missing from the books. Comparison of an inferred
companion plus own evidence against own evidence alone is the main transfer
question. Compare the actual companion with the other one separately. A benefit
only from the actual companion would leave the inference step open. These are
constrained completions. The alternatives come from an assessor, and one must be
assigned to each context. This test does not measure open generation.

## Checks against repeated passages and label errors

The [screen](../observations/senses/screen.py) uses all PG-19 training books
even before title removal. Set aside a panel if **any** of its four passages
contains **any consecutive six alphabetic tokens** found together in the books,
or the entire alphabetic sequence if shorter. Work across paragraph boundaries
within books for this check. It leaves 941 panels, including 207 mixed. Also
check a stricter subset excluding any four alphabetic tokens covering X seen in
training and applying both exclusions to three earlier English collections
(Brown, Books and Tatoeba). This leaves 656. These filters see the full passages
for evaluation only. They remove common phrases as well as some actual copies,
and cannot establish the independence of every other source.

A centered copy in the training books would allow X at precisely its observed
position. Excluding X prevents that direct support for the main comparison.
Copies can still affect other positions, and they can help the direct
continuation rule. Show screened and unscreened results. Require independent
book collections to support the same position as a further robustness check.

Check usages against
[plain usage templates](../../corpus/entries/markup/README.md). For a separate
stricter check [locate](source.py) each exact passage including its emphasis in
an English usage template or a literal quotation passage field. If each maps to
a unique source definition by revision and line, compare these four locations
with the extractor's pairing. Keep any disagreements in the main analysis and
report them separately.

## Interpretation decided in advance

The primary question concerns matching on the 941 screened questions, followed
by the mixed and quotation groups separately. Require the lower descriptive
bound above one half for evidence of recovery, then check signed positions
against the mirrored and exposure-rotation controls on identical questions. If
an unsigned check is as effective, avoid attributing an effect to the exact
orientation. Check continuation transfer on the corresponding overlap-screened
subset, with both assignment directions saved first. All other comparisons,
including stricter checks, are diagnostics.

Report correct, tied and wrong decisions and descriptive bounds of 1.96 standard
errors across spellings. Calculate paired differences within spellings,
including ties and cases with no candidates. Spelling groups can share authors,
topics, book evidence and candidate sets. The bounds are descriptive and do not
adjust for the number of related checks. Dictionary agreement is an external
indication about Meaning, subject to grammar, collocation, discourse and
editorial convention.
