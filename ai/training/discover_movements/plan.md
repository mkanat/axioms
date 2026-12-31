# Choosing the movement and finding its boundaries

## What we already saw

[Similarity from Symbols](../../symbols.md) suggests aligning on Mass, then
Mobility, then using a Collection as a new origin. Other studies here chose
particular starting shapes, such as
[a movement near a question mark](../questions/README.md),
[exchanging two participants](../participants/README.md),
[changing the middle of two reversed endpoints](../reversal/README.md), or
[moving across a word](../movement/README.md). We knew those results when we
asked what movements a more general search might return.

This plan fixes the comparisons **after** a survey of training, inspection of
links for the leading movements there, and a run on Tatoeba development. The
development rows supplied the initial results on the observed movements and
openings. We have not run our search on Tatoeba test. Other studies have used
that split. We have received the files from independent
[challenge](challenge.md) authors and reviewers without opening the sentences or
tabulating the replies. No challenge predictions yet.

## Which movements recur?

Use all case-folded training rows of 4–16 tokens. Punctuation counts toward
length. Retain the first instance of each row. Permit at most one unmatched
token on each side. Require the remaining inventories including multiplicities
to agree, in a different order under **every** possible choice of omitted
occurrences. Among all pairings of equal retained Masses count runs that stay
consecutive in order on both sides. Keep the unique alignment with fewest runs,
naming those Collections from the source in order. Record where the omitted
Masses belong. Read both ways. No conjunctions, names, spellings, punctuation or
order templates were picked before counting.

Rank by number of unordered aligned pairs, ignoring widths. Count, separately,
different Collections at the least varied position crossing another Collection,
orienting each pair by the smaller representation in [mine.py](mine.py). Check
the ranks again after removing pairs involving the most frequent contributor.
For the following tasks take the leaders by number of pairs under four
conditions. We know the leaders now.

- **Keep** every Mass and move some of them. A B C D → A C B D.
- **Replace** one Mass with another while moving some. A B C . → B A C ?.
  Include the two particular changed Masses in the selection, and test the
  inverse too.
- **Add a Mass**, choosing the most frequent **order**, leaving its identity
  open. A B C D → A C [new] B D. Test the inverse deletion too.
- **Remove a particular Mass**, with its spelling included in the choice of
  movement. A , B C → B A C.

The grouping and choice by count are ours. They cannot tell us on their own
whether an utterance retains the same Meaning.

## New utterances

Use the same search to find Tatoeba test pairs instantiating each of the leading
movements. Give the writer just the source and the task above. These are
**conditional** trials. Test answers tell us which task to attempt. Every
expected string is observed in the test split. Collapse multiple acceptable
targets into one question per distinct source per task. Also try the addition
task while giving the writer the visible beginning of the desired restatement
through A C. Collapse by source and beginning here. Report exact whole targets
including punctuation and abstentions. Use the linked subset where every
accepted target has a direct link or shares translations in two or more
languages with the source. Also report cases outside CK, with a previously
unseen combination of crossing Collections, and where all source and target
strings are absent as training stretches and differ in at least two positions
from every training row of the same length.

Try all positive widths, subject to the visible opening and any single changed
Mass. Each choice of cuts gives one insertion when applicable. Rank cuts by the
largest number of Collection edges (first and last Masses) matching together on
two or more training observations, then their count, then how often the widths
occurred, then the earliest cuts. For a removal only use witnesses with that
Mass for the edge counts.

Use the first and last positions inside every Collection as potential origins
for the new Mass. At an origin, count the observations where the occupying Mass
recurs and always predicts the same new word. Order the origins by these counts.
Use the proposed cut's Mass at the leading origin to choose the most frequent
insertion there. Consult successive origins to resolve ties or absence. Then use
total count and alphabetic order. When checking fresh rows, refuse any
conclusion that can keep all the retained Masses in order.

**Controls.** Compare uniform choice among distinct generated rows, and
selection by width count alone with the frequency of the removed Mass to settle
ties. The [signed adjacency](../questions/placement.md) comparison sums the +1
count divided by the peak positive offset count for each successive pair,
including boundaries. The combined rule uses that sum just after the number of
simultaneously matching edges. These all choose among the same outputs with the
same proposed insertion per cut. Record whether applying the inverse movement to
the chosen answer returns the source and how often that recovered pair matches
the test pair.

## How the earlier positions help completion

For the [independent pairs](challenge.md), require the author-intended output on
**both** members. Also count all individual hits. Report whole rewrites,
completions with the source and next words with just the second opening. Keep
these results strictly separate.

For the latter task align only the Collections before the insertion. The writer
gets an opening and the selected movement. The probe itself tells us the next
position is where the new Mass should go. Compare the leading origin alone, all
other origins, the last alone, the most frequent insertion, and choices by
counts at the same signed offsets over ordinary training, restricted to the 190
learned insertions. Try the existing [nearest](../completion/positions.py) on
the same opening, searching without that restriction. Repeat on the available
**distinct** test restatement openings, again accepting any of their answers.

Measure how misleading the movement instruction can be on other text. For each
natural restatement opening try to find another unseen test opening with the
same last word and length, excluding the actual restatement openings. Take the
first reference for each control, and sample by digest of text without
replacement. Also use 1,024 distinct ordinary four-token openings selected by
digest, from 5–16-token test rows. The two control panels can overlap.

Training cases and held-out pairs can share fragments and owners. The directions
share evidence and often describe the same pair. Report counts as descriptions
of these observations. A blind reader and a program using aligned positions
answer different questions. Reader choices and links enter evaluation only.
