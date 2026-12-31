# Do the new decisions transfer to fresh vocabulary?

In [the preceding comparison](../later/plan.md), a shared-neighbor rule chosen
before the prompts recovered 48 of 64 endings after rephrasing a decision, and
gave both correct continuations in 16 of 32 pairs. In 16 other pairs it selected
the same answer twice. Among the alternatives considered, this one deserved a
further test before attaching weight to an apparent gain. Giving the same credit
for unsigned neighbors earned 45 single answers and 13 pairs. A subset chosen
greedily without repeated decision words gave 20/28 and 6/14 pairs with the
signed count.

We planned a new test with 96 shorter contrasts, before reading them or running
the new inference. Eight fresh prompt authors will each write twelve sentences
with four alternative words in the same position under
[these instructions](authors.md). We exclude the 71 spellings in the
[earlier list](earlier.txt) from the four alternatives. The writer decides which
two alternatives resemble the two others in the given sentence. All trials enter
the main score. Use two more agents per item to check the assignment
independently, with both orders counterbalanced and no method or author
judgments visible. Report separately the cases in which both choose the author's
pairing. Also retain the first cases by digest greedily without reusing any of
the four spellings. These are tests of designed contrasts, with one model family
for authors and readers.

Each question supplies three cases in one prompt. Two complete reports
illustrate arbitrary labels, which must be combined with an additional
identifier. One of the two new wordings appears in the third observation.
Require an exact report following the same cue, including the identifier and
period. Independently repeat the trial for the other wording. We construct no
label dictionary from the author's intended meaning. The program sees no
alternative answers, repetitions or pairs of new wordings. The two possible
reporting patterns are demonstrated as in our earlier test. This is a test of
choosing between plausible wordings with a common context, within an
intentionally simple reporting format.

Apply the [earlier grouping rule](../blocks.py) and
[three-way alignment](../signals.py). Compare the two prior and one current Mass
by the [full-count rules](../later/controls.py), adding the numbers of matching
signed observations up to the smaller observed share for each position. The
primary test is complete paired success on PG-19, comparing signed immediate
positions to pooled immediate positions. Report how often both choices were
reversed or both outputs were the same. Also compare the reflected count,
restricting to punctuation and markers, removing all visible neighbors,
spelling, size and frequency, as in the earlier controls. A tie gets half on the
individual choice when one of two is correct. Only unique correct endings count
for the pair.

Check scale with the smaller PG-19 indices including 1, 10, 100 and 1,000
million tokens, and check the same procedure independently on Tatoeba. A further
diagnostic allows both new words to be seen at once and chooses whichever
one-to-one assignment has the greater sum of similarities. That two-way question
is easier and uses information unavailable to the completion procedure.

Before any results, we record the inference code and the prompts with digests.
We will not choose any comparison based on its performance and then treat that
as independent testing.
