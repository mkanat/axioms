# Do descriptions transfer beyond a single ending?

The [factual test](../descriptions/README.md) repeatedly learned one association
from the same nine titles. Here we will test many position changes once each.
Use the [Structured source](../../corpus/README.md) with its training,
development and test articles kept separate. Also run the earlier snapshot as a
check of sensitivity to the source. Their article identifiers overlap.

## Task and primary count

Take a naturally occurring sequence of three words followed by a known short
heading in a held-out article. Pair it with a second such observation where only
the middle word of the three changes. Supply both possible headings in
alphabetical order to each triple independently. Give each pair of prompts
credit **only if both actual names are strictly preferred**. Report this count,
the count of fully reversed pairs, and the separate numbers of right, wrong and
tied preferences. The primary comparison is the count of fully correct pairs on
Structured test articles using the inferred words versus using the same number
of words borrowed from other triples.

This is a discrimination test that supplies the alternatives. The program
constructing examples necessarily observes the reference labels. We will freeze
the rules before running them on the test articles. For scoring, the assignment
of the two titles goes into a separate key.

## Controls against shortcuts

Use each held-out article, triple and name once. Require the same number of
words in the names, no words in common between them and final Mass frequencies
within a factor of four. Neither actual continuation nor crossed alternative may
occur after the triple anywhere in training. Titles represent one to four known
alphanumeric spellings. Their appearances in test articles need not be the same
senses as the headings.

Use the [earlier method](../descriptions/align.py) to infer descriptions from
titles occupying the next position in training. Omit all the potential held-out
titles from donors and from headings of articles supplying placements. The names
being compared are still known by their own introductions. Keep up to ten words,
removing spelling matches to the visible triple and either heading. Count how
many occur within the first 20 positions of each candidate introduction. Keep
every pair, including positions with no usable inferred words. Ties make no
decision.

For the main control rotate the inferred lists halfway within groups of the same
list length. Also check the immediately preceding position, equal numbers of
words from both directions, later opening positions, matching the visible middle
word alone, adding it, repetition alone, the first remaining descriptor and
removal of the most widespread descriptors. Report the subset where neither
triple nor either name occurred among even the potential development examples.

## Development

On Structured development we tried limits of one, five and effectively unlimited
uses of each triple, one, three or ten descriptors, initial spelling similarity
versus exact occurrence and several controls. We chose one use per triple for
breadth and ten descriptors to recover more decisions. After removing the
spelling overlaps, the inferred words gave 188 fully right and six fully
reversed pairs among 3,076. Rotation gave 17 fully right and 11 fully reversed.
There were many ties. We added a check removing descriptors on at least one
percent of all lists because a single word appeared on 3,578 of the 6,152 lists.
