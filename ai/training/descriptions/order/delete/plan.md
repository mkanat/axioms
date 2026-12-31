# What if one of the Masses is missing?

After [ordering supplied words](../plan.md), try a harder question. A writer
receives a prose paragraph and the words of its short description in
alphabetical order, **except for one word**. The writer gets no gap or positions
in the short row. It must find the missing Mass, restore order and write the
complete description. It knows the final length is one more than the number of
words supplied.

This plan comes after seeing ordering results on development and before omitting
any words or running an omission study. Use the same
[corpus](../../../corpus/descriptions/), eligible short rows of two to seven
tokens with two or more distinct spellings and the same two partitions of
training as for ordering. Exclude the arithmetic reserve from the initial
development study. The final study can use all complete training pairs. Freeze
decisions before inspecting the shared test.

## Hide a Mass and its position

Use one request per eligible page. Select a spelling uniformly from the
**distinct** short Masses and remove one instance. Use the Python 3.13 standard
library with seed 83429, one sequence per partition, calling `choice` on sorted
distinct spellings in eligible page order. This is a sampling rule only. Nothing
in the writer can use the stream, page identities, chosen indices or reference
order. Supply the remaining multiset in sorted order, retaining punctuation and
repetitions. The request reveals no facts about whether the removed word occurs
in the prose.

The primary comparison is on all eligible articles with distinct short Masses.
Report repeated spellings separately, and separate the cases where the removed
Mass remains in the bag. Measure recovery of both the missing Mass by itself and
the **entire recorded order**. Count any abstention as a miss. Compare pages
with a complete multiset absent from all training short rows, including where
the Mass is absent in the supplied article. Report new orders of known bags, the
first occurrence of each distinct supplied multiset, and both gains and losses
on the same requests.

## Use one Mass to find another

This is a test of
[changing origins](../../../../symbols.md#3-changing-the-origin). Start with
observations that a spelling A is in the supplied multiset. Suppose the last
word of two different descriptions with the same remaining words occurs two
positions to the right of A in each corresponding paragraph. Then a new word in
that position is a candidate, even if it never occurred in training. The reader
has to infer the site in the description separately.

For every earlier complete short row, consider removing one occurrence of each
distinct Mass X in turn. The **remaining multiset B** is the key. Several
positions for the same X produce one observation per article for that key. Count
which X accompanied B and whether X was present in that article's paragraph. For
every different A in B present alongside X in the paragraph, record the first
X's signed displacement from the first A. Also retain the first X's position
from Start. An occurrence of X left inside B is never an origin for itself.

Use the first A of the request as an origin. Take the Mass Y observed at the
same signed displacement in the new paragraph as a candidate. Require this to be
the first Y there. Then the same displacement identifies X again when applied
back to the old paragraph. Require A and Y to differ. Also require at least two
distinct earlier X at that displacement for B and A. This is evidence of
**Mobility**. It need not show that Y means the same as either earlier X.

Among candidates, prefer in order

1. More distinct supporting origins A.
2. More observations of these displacements, summed over those origins.
3. More observations of Y beside B with the same presence or absence of Y in the
   corresponding paragraph as in the current paragraph.
4. More observations of Y beside B, ignoring its use in the paragraph.

Resolve residual ties by alphabetical order of Y. When no transfer is possible
use the last two counts alone. If no observation supports any choice, pass. The
**presence** control always uses the last two counts alone. The main question is
whether signed transfer improves complete writing over that control, including
on familiar bags. Keep evidence about new bags separate. Literal completion of B
cannot generate one of those.

## What does each piece do?

- Use only complete short row counts for B, without any prose. Also compare
  preferring available candidates inside the paragraph.
- Reflect all signed displacements, or treat displacements of either sign at the
  same absolute distance as equivalent. Use Start as the sole origin.
- Allow one earlier filling to suffice. Drop the check that the proposed Y is
  its first occurrence, using the strongest single match per origin.
- Count all possible omitted positions separately in training, compared with one
  vote for a repeated spelling. Keep the requirement of distinct fillings where
  applicable.
- Allow evidence for A with X from any training description containing both.
  Check this relaxation on its own and as a fallback when the exact B has never
  occurred.

Give each proposed Mass back to [the ordering reader](../plan.md), added into
the same sorted multiset. Now the writer can use the new Mass as another origin.
It receives the first and last position of each supplied word in the paragraph,
including the proposed one, and no signal of which word was inferred. Compare
ordering with and without paragraph evidence. The first alphabetical best order
is the literal response. Report shared credit among tied orders too, conditional
on the one spelling actually chosen.

The ordering study supplied all the words, including the word hidden here. Count
how often knowing the missing Mass would still leave the order wrong. Keep this
comparison in a separate scorer. Its answers or choices cannot guide the current
writer. Test invented examples and independently recompute a sample of word
decisions from training observations.
