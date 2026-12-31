# Checks added during development

These decisions follow the signed-position and free-writer pilot measurements on
development data. Both held-out partitions remain closed. They supplement the
[reading design](plan.md), [position study](positions.md),
[balanced challenge](balanced.md) and [withholding study](unshared.md).

## A repeated reply can give the game away

At Start a source-free deterministic writer always has the same inputs. The
first pilot allocation gave every one of the 24 [flow](flow.md) readers in `dev`
repeated copies of one text. One saw it 11 times. The same pattern occurred in
23 of 24 packets for `calibrate`, up to nine copies each. The 64 occurrences in
each partition accounted for the entire excess of distinct article options over
distinct visible texts. No agent had been asked to rate them. The other panels
already had distinct displays across articles.

Keep the original article sample. In the flow view combine identical displays
globally, including opening, reply and stop. Assign repeated displays first to
one pair of readers per distinct display. Each receives the material just once.
Neither can receive another display for **any** of its articles. Apply their
ratings to the same display wherever it occurs. For all other views keep
separate assignments across articles and check the amount of repetition.
Agreement in every view counts a jointly rated display only once. Show distinct
display counts by method. Article rates still count every article. Those counts
involving repeated texts depend on the same opinions. In particular there is no
evidence for the quality of a distribution of different source-free Start
replies. A shared flow judgment can combine with different source judgments.

## Which parts can be copied?

For the [live writer](../write/), two additional checks are motivated by a
strong direct-copy result in the uncalibrated pilot. It tracked both offered
values 465 times out of 529 at the immediate cut and wrote the exact four words
through each value 338 times out of 525 at the earlier cut. Both rates exceeded
the paired writer. Evaluate the same articles after replacing both source
numbers by the same single token `□`. This can induce unfamiliar input, and a
writer can simply repeat the square.

Also keep two subsets. In the first, the Simple word directly before the desired
number differs from the ordinary word before its unique occurrence, or the
latter has no preceding word. Require a word on the Simple side. In the second,
use the last three preceding words with the same rule. At the earlier cut the
latter condition excludes copying the entire required answer from any single run
of source text. Exchanging the values preserves this exclusion for the
replacement. Count exact success in **both** source conditions, occurrences at
the designated position without requiring those three words, and output when the
two numbers are hidden. No agent ratings are involved.

## Dependence among questions

For the ordinary role decisions, count cases with no matching Mass at the same
signed offset, no matching Mass at any preceding offset, and a disagreement
between the signed training comparisons and the unordered literal alternative.
For the [withholding study](unshared.md), compare all questions with those whose
masked four windows were absent as a unit from A and B and which are the first
occurrence of those exact four windows in this partition. Use stable article
hash order. Count the strict reciprocal cases separately. A reversal of
assignment order may be very rare. Report the integer observations on each side
even when an equal-weight estimate is unavailable.

Each article counts at most once in a row of any summary. Give raw changes
between rules. For the paired placement comparisons give descriptive standard
errors of the average within-article change using the sample variance of the
per-article differences. Also combine variances for two equal-weight order
groups when each contains at least two articles. Articles can reuse templates
and facts even after exact repetition checks. These calculations illustrate
sensitivity to article variation under an independence assumption. They do not
cover changes to training sources, multiple comparisons, or systematic errors
shared by readers. Keep the original main comparisons separate from the
supplementary ones.
