# Do the prose decisions carry over to books?

This plan precedes the PG-19 development run. The previous
[book study](../../passages/scale/README.md) used the same partition with
different decisions and a sample of requests. These are new predictions on a
reused corpus. We already know some books contain long runs of formatting. The
comparison tests whether decisions specified in the Wikipedia studies carry over
to a different scale and type of text. We use the PG-19 training observations
for **all** votes here. No Wikipedia wording or labels enter them.

## Evidence and openings

Use [Similarity from Symbols](../../../symbols.md). A Mass supplies an origin.
Extend it to a Collection of adjacent Masses. Check which positions following
this Collection were actually occupied. A whole continuation is one observed
arrangement. A vote at each successive position can favor another arrangement
attested at the same origin. The second procedure still requires the survivors
to agree at every preceding column. Neither can give a genuinely new six.

A book offers another set of observations. A repeated Mass could sometimes have
a more consistent Meaning in a single book than in unrelated books. Whether a
Collection can recur in the same relative position is one way to test for a
local regularity of use. An exchange of two Collections is a stronger test of
Mobility, permitting the answer to differ from all prior observations. These
interpretations do not identify a referent or establish equivalence of Meaning.
Exact agreement can also reflect punctuation, orthography, dialogue conventions
or recurring templates.

Use all 28,600 training books. Apply the published
[raw word screen](../../corpus/overlap.md) to development and test. Exclude
books with any exact training run of at least 256 words or at least 1,000
covered words in total. Preserve every paragraph and its order in the remaining
32 development and 59 test books. The [shared positions](../files.md) use
case-folded spellings with numbers and punctuation retained. Page equality here
means book equality. The ordering of books breaks ties within training. Reset
local history at the start of each held-out book.

Give each nonempty paragraph prefix a turn, including the last just before End.
There are 1,711,717 development and 4,330,861 test turns from the corpus
inventory. Predict six positions or stop at the first End. Writers may inspect
only the prompt, their own words, training and, when specified, earlier supplied
paragraphs in that book. Finish writing before reading the answers for
evaluation. Each later opening includes what the author wrote. This is
completion of supplied prose, with no evaluation of sustained independent
writing beyond those positions.

## Comparisons

Use the same implementations as the Wikipedia studies, except for indexing long
local histories. Resolve all ties by earliest supporting occurrence.

1. **Training.** Use [One and Three](../literal/), requiring one occurrence or
   three distinct training books. Elect both the whole reply and a continuation
   by successively restricting to the column winners. Compare each support rule
   with the other separately by ballot. Compare ballots on the same support.
2. **Return.** Use [the exchange](../returns/plan.md) from an arbitrary earlier
   X to an aligned later position. Apply the primary and column rules with their
   One fallbacks. Compare each with its fallback everywhere, even when there is
   no exchange. Primary endpoint for the whole ballot is six real positions. For
   columns report +1 as well. The rarity cutoff remains one in 3,100 training
   positions.
3. **Earlier prose.** Use the two direct writers selected by the
   [Wikipedia development rule](../history/plan.md). Use their respective
   support choices and gates without choosing again on books. Compare the joint
   history J to the literal decision it can replace. The column endpoint is +1
   including End, the whole endpoint is six real positions. Compare J to using
   only earlier paragraphs E or only the visible part of the current paragraph P
   with the same gate. For a control apply the E decision to S, which permutes
   alphabetic Masses in place within each earlier paragraph. Keep punctuation,
   boundaries, letter counts by spelling and alphabetic positions intact.
   Compare E directly to S. As in the original, a donor within the current
   opening needs six visible _following_ positions. J pools all widest matching
   occurrences before voting. We will verify identical decisions against the
   independent short-history implementation on small inputs.
4. **Combination.** As secondary comparisons try the return first, using J
   elsewhere, and the converse, separately by ballot. For this comparison use
   One as the common literal answer. A source has priority only if its complete
   proposal differs from this answer. Report the size and outcome of actual
   disagreements. The decision tests whether the two sources are redundant.

Record the exact Wikipedia choices and the implementations used before any test
writing. Fix the comparisons here. Development checks engineering and describes
behavior in another set of books. Any additional comparisons it suggests will be
marked separately.

## Measurements

Count abstentions as misses, distinguish immediate End from declining to answer,
and measure +1 both including and excluding End. Require enough actual positions
for each exact two, three and six. Also score the complete reply through the
first End or all six. Report paired gains, losses and opportunities, even on a
fallback. Use all positions for the main comparisons. Repeat on paragraphs clear
of a complete match anywhere within a training paragraph or any shared
32-position run. As an additional check on publisher and archive matter, repeat
the clear comparison after removing the first and last 5% of turns of each book,
rounding each removed count down. Check openings ending in a Mass absent from
training. Also examine all-alphabetic continuations and the earlier
[interior check](../../passages/scale/README.md) requiring eight visible and
eight remaining, alphabetic last two and next Mass, and no training occurrence
of the centered sixteen. For longer strict continuations also require all target
Masses alphabetic. These restrictions describe the author only and never choose
a prediction.

Compute exposure [after writing](../overlap/plan.md). The One width at the end
of a Collection establishes whether it was present anywhere in training. At the
last of the six following turns, a width of at least six establishes exposure of
the target. Also check earlier supplied paragraphs and the **currently visible**
part of the same paragraph for that exact run. Distinguish sixes missing from
training alone from sixes absent from all three legitimate sources. Check which
returned sixes actually written, correct or incorrect, have that stronger
novelty. Report how often a new proposal matches the author and how often a new
target can be supplied. A direct literal or J reply cannot recover a target
absent from all three.

Overlapping turns are dependent. Group paired counts by book. Report books with
net gains and losses, equal-book mean percentage-point change, its across-book
standard error, the range of pooled differences on dropping one book, and the
results without the longest book. The longest retained test book supplies
839,343 turns, 19.4% of the total. Also show how much of a positive direction
survives removing up to three books with the largest positive net contributions.
Distinguish an occasional large gain in repeated passages from a result that
holds across many books. Use descriptive comparisons. Different genres, residual
quotations, repeated templates and unpredictable but valid continuations all
limit the interpretation.

## How much of the book matters?

Added after synthetic checks, before any writing on PG-19 development. This
secondary analysis changes the amount of visible evidence while keeping the
Wikipedia gates and votes fixed. Start with P. Compare it with J retaining only
the immediately preceding complete paragraph and the visible prefix, then the
preceding ten paragraphs, one hundred and all earlier paragraphs. Use the same
requests, including at the beginning of a book where some histories must agree.
Compare each step with its predecessor. Also compare full history directly to
the last one or ten paragraphs. A late witness in a tie is not sufficient
evidence that adding that part of the book affected the answer. These
comparisons address that question directly.

For the full J column rule examine +1 separately. When J passes its gate,
identify whether the winning first Mass had backing at the widest alignment only
in earlier paragraphs, only inside this prefix or in both. Include **all**
winning first-column sites, even those rejected by later columns. Break down
paired changes by that source, the width of the alignment in J (1 through 5,
then 6 or more) and whether it was shorter, equal or longer than the training
alignment. Count absent training support separately. Count the subset with an
alphabetic next Mass in the reference.

Also count alphabetic spellings with **zero** training occurrences. For the
author, how often is the next spelling new even within the current book? Has it
appeared just once before, or more often? For J and return column replies, ask
the same about their written spellings. Distinguish previous appearances in
earlier paragraphs, this prefix or both, even if they were unavailable as
six-position donors. Count these appearances only in the current book. With the
allowed evidence, a truly first occurrence of such a Mass cannot be written.
Combining seen spellings to supply an unseen Collection remains possible.
Separate that task from recovering one spelling after an introduction.

## Checks and examples

Because the earlier sampled book study found repeated punctuation, separately
count author sixes with no alphabetic Masses and with at least four. Count the
latter in clear paragraphs too. From clear paragraphs retain a reproducible
illustration per condition, if present. Choose the smallest value of the history
control's fixed integer permutation on the request number. A selection
illustrates one outcome. Counts across all requests determine how typical it is.

- On sixes with at least four alphabetic Masses, show a One success, a J success
  on a training-absent but locally supplied target and a J loss on a training
  success. Also show a return success and a changed six that misses where the
  author's six was absent from every source. These use whole votes.
- For +1 on the stricter interior condition, show a gain and a loss on using
  full J in place of the last hundred paragraphs when both column proposals are
  alphabetic.

Check the first, middle and last turns of each book and every 32,768th turn
starting at zero. Independently scan the local positions, including each
shortened history, on every such turn. Recount the training choices there where
the last up to three positions give at most 25,000 projected sites for the
required checks. Report the number checked. Also compare return scores against
the common scorer, every training exposure against the later One widths, and
every six-position local exposure against the later J widths.
