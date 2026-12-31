# A smaller question than reproducing an ending

This is a follow-up to the [size comparison](../size.md). We know the line and
word results. This plan fixes the new tests before scoring them. The primary
English material is the same five samples with their own sentence boundaries. We
train anew on the other four groups of each sample. No tags, word lists,
examples of English rules or readings of Voynich enter training.

## Discovery

For each word as origin, list the distinct words one place to the right. Group
them by first sign. Do the same one place to the left, using the last sign.
Compare every pair of origins with at least 20 different neighbors each in that
direction. A sign favors the origin with the larger fraction of its list bearing
the sign. Count equality as half. Rank pairs by the mean of the two fractions
correctly assigned in training, giving the origins equal weight. Break ties
alphabetically. No shared meaning or category is presumed.

Keep the winner and the top ten in each direction before examining held words.
For each origin score each different held neighbor once per group, excluding
neighbors placed with **either** option in that column in training. Report the
two sides and include ties. Compare the opposite edge of each neighbor,
retaining the original pairs. Also measure the rank and transfer of `a/an` on
the right and `is/are` and `was/were` on the left. These named questions come
from us. Measure wholly unseen neighbors separately.

Run the blind search also on English cut to match the folios and on the two
readings of ambiguous Voynich spaces. These are descriptive controls. Discovery
of a recurring distinction does not identify what the words mean or imply that
they are interchangeable in any particular sentence.

## Checks with known answers

For the three named contrasts also score adjacent words in the original held
English, avoiding accidental neighbors created by dropped punctuation. Check
`a/an` used as an article and the two verb contrasts immediately following a
common noun. Score against the actual text even when the noun and verb disagree.
Use Brown's annotation only in the checker.

Separately take the distinct common nouns tagged `NN` and `NNS` in the held
passages, excluding spellings marked both ways. For each verb contrast exclude
any noun witnessed in training at either −1 or −4 from either verb. Pair a
singular with a plural by fixed hash order without reuse within the group and
contrast. Give the two forms of the verb and put each into one of two slots.
Score both simple subjects and the same subjects with the other noun
intervening.

- `The key ___` and `The doors ___`
- `The key near the doors ___` and `The doors near the key ___`

Compare the votes from the varying positions, with one vote per position. Report
−4 alone as well as both together. Check what remains when both nouns share
their last sign and when both were unseen. Also compare a word's set of other
signed immediate positions in place of its last letter. Each position shared
with more of one list than the other casts one vote, then the majority casts the
word's vote. Use ties throughout. The templates and labels specify the
examination. The learner gets no indication of which position is the subject.
This tests number in controlled frames, with no claim that every constructed
phrase is sensible.

Summarize separately by sample. Five folds of a sample reuse training text.
Repeated words, pairs and templates are dependent. Treat score ranges as
descriptions, with no claim of independent trials or a population bound.
