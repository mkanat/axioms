# Scaling the signed immediate positions

Written before scoring. Train on the first 1, 10 and 100 million supplied PG-19
training tokens, finishing the paragraph. Preserve tokens and case. Use the same
2,048 most frequent lowercase alphabetic words in the first million throughout.
Break ties alphabetically. For each A take the _other_ B covering the most
distinct signed neighbors of A. Use every in-paragraph neighbor, including
punctuation. Count repeated observations only once per side. Also take the best
B among words with half to twice as many distinct signed neighbors as A. Both
choices depend only on training.

Use every internal occurrence of these A in 8–30 token Brown test sentences
beginning with a capital and ending in a period, excluding the three documents
with known PG-19 overlap. Replace just A. The estimand weights occurrences
equally. Record whether B has been seen between these two neighbors together,
only separately, or lacks at least one signed neighbor. Only the last category
requires a new signed position.

## Primary falsification

At 100M, does the unrestricted choice yield at least 95% grammatical sentences
where a signed position is new, at least 100 positions are shared and forward
coverage reaches 90%? If empty, report no such support and use the first
nonempty threshold among 80%, 70%, then unrestricted coverage with the same 100
shared minimum. State which claim this actually tests. No selection by grammar.
Sample 96 times independently and uniformly with replacement from the fixed
eligible occurrences, or enumerate if smaller. Conditional on this corpus and a
fixed grammar label for each output, even repeated draws from one source give
independent Bernoulli draws. Reject with 10 or more definite grammar failures
in 96. Exact one-sided size 2.19%, power 92.52% at 85% grammatical. For
enumeration compare the fraction directly. Count uncertainty in favor of the
claim. No inference to new documents or correction for judge bias.

## Comparisons

Draw another 96 with replacement from all eligible Brown occurrences for paired
descriptive comparisons between sizes and between the two rules. Report changed
choices, gains and losses, high-score coverage, and how often the unrestricted
word is much more frequent. Show support by shared-count band and sighting
class. Resample Brown documents together to check variation. Neither screen on
prior sightings nor use the held sentence to choose B.

Two independent model readers will each see only shuffled sentence IDs and text.
Assign G for grammatical on any ordinary English reading, F for a definite
grammar error, U if undecidable. Ignore meaning, implausibility, style, and
spaces from tokenization. Do not repair words. Judge the whole sentence. Save
both decisions and resolve all differences by rereading blind. Count G as a
success, report U separately. All edits differ from the given original.
