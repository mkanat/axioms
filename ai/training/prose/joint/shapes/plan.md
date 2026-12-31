# Can all ten joint observations settle a first-column tie?

After seeing the [development experiment with a chosen origin](../plan.md), we
ask a different question. Instead of committing to X, take all five earlier
Masses and ask which of the positions actually agree with a proposed word. This
is a direct extension of
[Combining the Matrices](../../../../symbols.md#4-combining-the-matrices) and
the [ordered triples comparison](../../overlap/collections/plan.md). There is no
supplied set of candidates. In this test, a tie in the visible training column
generates the choices.

## Original candidates

We sample whole articles from the [shared prose split](../../files.md). Use
every ordinal j for which the high three bits of
`(j × 11400714819323198485) mod 2^64` are zero. This gives about one eighth of
the articles, 8,951 with development prose. The small rehearsal uses every
article. The sample limits the size of the tables and has no effect on the
answers. Every sampled nonempty opening counts. Retain the
[One column](../../literal/plan.md) answer unless all of the following hold.

- Five or more positions are visible.
- One's longest matching ending is one through four positions wide and at most
  256 sites have that ending.
- Two or more different first Masses, possibly including End, have equal highest
  vote counts. Consider **all** of them. Later words are immaterial.

Keep candidates in order of first supporting site for resolving any remaining
ties. Counting the remaining columns independently in the group supporting each
candidate checks the original One decision. No withheld word, total paragraph
length or article annotation is available. The eligibility test ensures that
**none** of the possible continuations consisting of the last five and the next
Mass is a sequence seen in training. Even the last five alone were never seen,
since One's width is below five. The shorter ending was certainly observed with
each contender. The separately scored question of a reply absent after an
**entire** known ending belongs to the earlier experiment.

## Positions compared

For a proposed Y put Y at zero. At each of five distances check whether the
visible Mass there was observed at that signed position before Y in a training
paragraph. Also take every pair among the five positions. For instance, a row
can have A at −5, B at −2 and Y at zero. That supports exactly this triple,
regardless of the three intervening Masses. Every counted triple must occur in
one row. A shared witness with the other triples is not required.

The main comparisons use five positions separately (`singles`) and all ten
ordered pairs of them jointly (`triples`). Elect the Mass satisfying the most
conditions. Also ask whether using the ten conditions only to resolve ties in
the five helps (`after_singles`). Compare these with a row anywhere in which the
same three Masses occur in order within five steps regardless of the actual
spacing (`loose`). Displace all ten checks by five places in the position table
(`moved`). This permutes the ten shapes without changing the identities or
number of Masses checked. Order shapes by increasing total span 2 through 5,
then by increasing distance between the two earlier Masses 1 through span minus
one.

The second main comparison allows counts from the paper's
[position tables](../../../../symbols.md#2-similarity-by-set-of-positions). Each
condition gives one vote to every contender with the largest positive number of
witnesses there. Compare votes from singles, triples, loose and moved.
Separately keep only the four triples using the last visible Mass (`touching`)
or the three with no adjacent pair (`separated`). Repeated occurrences can also
be counted directly by summing over the five or ten positions (`single_count`,
`triple_count`).

Compare with choosing the most frequent Mass in all training positions
(`frequency`), after the last Mass (`last`), after the last two then the last
Mass (`adjacent`), or after the successively shortened endings in the
[literal comparison](../../literal/controls.md). Retain Three and the
development-selected literal control. These can answer outside the tied set. End
is an ordinary proposed answer. Its training count is one per paragraph.

## Evaluation

Report exact next positions across the sampled pages, at tied positions,
separately by width, on clear paragraphs and on the first eligible position per
article. Do the alternatives ever all have the five pair witnesses and the
consecutive triple? Count accuracy in that group. Keep the fully alphabetic
subset with every contender and all five visible positions alphabetic. Show the
subset where every contender meets all ten tests. Count opportunities where any
tied answer could give the author's first Mass only after writing. A Mass that
lost the first ballot cannot be recovered by breaking a tie.

The small 500-page rehearsal yielded 10,771 ties involving 36,128 alternatives.
On those ties, checking each position separately settled 1,047 correctly and the
joint checks 1,141, against 750 in earliest-site order. The strongest of the
tested counts in the rehearsal gave a vote for each largest total irrespective
of exact spacing, with 1,293. This makes preservation of **both** Masses a
useful control on any apparent benefit of exact positions. No development
support for the ten-position comparisons has been collected yet.
