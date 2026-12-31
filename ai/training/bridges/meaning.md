# Does the new sentence still say the same thing?

Four utterances by CK in Tatoeba have this form, with the spellings linked to
the originals. Punctuation has been spaced and the utterances aligned for this
comparison under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

| Beginning  | Observed word                                           | Remainder         |
| ---------- | ------------------------------------------------------- | ----------------- |
| Tom didn't | [allow](https://tatoeba.org/en/sentences/show/6221185)  | Mary to do that . |
| Tom didn't | [ask](https://tatoeba.org/en/sentences/show/6115542)    | Mary to do that . |
| Tom didn't | [permit](https://tatoeba.org/en/sentences/show/6271810) | Mary to do that . |
| Tom didn't | [tell](https://tatoeba.org/en/sentences/show/3923771)   | Mary to do that . |

There are 122 other positions in entire utterances that accept just `allow` and
`permit` in our observations, and 136 for `ask` and `tell`. Their
[shares](README.md) are 122/1,303 and 136/24,929. The other ways to pair the
words give counts of 14 and 0, or 1 and 6. Even after allowing for how often
each spelling appears, 136/24,929 beats the smaller share in either alternative.

Both readers accepted the first exchange. Both felt the second changed the
assertion. You can tell someone to do something without asking them to.

Now switch to the book in which we first saw `allow room` (PG-19 `pg40126`).
Here is the tokenized original with case folded.

> it was long before this extravagant agitation subsided so as to allow room for
> thought or remembrance .

Changing `allow` to `permit` passed both the initial and the more demanding
reading below. Yet it **failed** the [two-book test](README.md) for new
positions. Eight initial books had `allow room`, only one later book had
`permit room`. And two later books had `ask room`.

Conversely, `allow water` in five initial books led to `permit water` in 13
later books, `ask water` in five and `tell water` in two. All three pass the
position test. One of those last examples runs “can you not tell water from
air?” Even a perfect prediction of the two spellings in order would leave their
relation in that use unresolved. The most widely repeated initial candidate,
`allow disclaimers`, illustrates a different problem. Fifteen books can carry
much the same legal notice. Use
`python3 -m ai.training.bridges.trace --group 84` to see the witnesses.

## Two readings in two settings

The [plan](plan.md) distinguishes the utterance used for grouping (A) from a new
passage in the initial books (B). We checked all 1,640 A utterances against the
raw training rows. The first setting tests every one of the six exchanges in
each group. In the second we take one donor passage per group, ranked without
using the pairing, and offer each of the other three words in its place. We
could extract a short, punctuation-delimited passage in 400 groups. Count the
ten missing ones as failures for each rule.

In each panel two fresh agent sessions read each pair of sentences in opposite
orders. A reader saw at most one comparison per group. We hid the proposed
pairings, source counts and outcomes in the other books. We used 96 sessions for
A and 48 for B. These are judgments by agents of the same family and their
errors can be correlated. No grades enter the original discovery rule.

We used S for substantially the same message, C for close senses but a changed
claim, O for direct opposition, U for another difference, X when either reading
was unusable. In particular, a change to participants, quantity, time, polarity
or request can change what was said. The two grades agreed exactly on 2,304 of
2,460 A comparisons and 1,052 of 1,200 B comparisons.

| Pairing                     | A both S /820 | A both S or C | A both O | B neither X /410 | B both S or C | B both S | B both O |
| --------------------------- | ------------: | ------------: | -------: | ---------------: | ------------: | -------: | -------: |
| Two-occupant share (Narrow) |           204 |           486 |       58 |              260 |           164 |       66 |       20 |
| Other two pairings, mean    |          30.5 |           230 |       30 |              187 |            73 |       12 |     10.5 |
| Two-occupant count          |         201.5 |         486.5 |       57 |              260 |           164 |       65 |       20 |
| Letters in order            |           116 |        350.33 |    38.67 |           224.17 |        122.83 |    37.83 |     12.5 |
| Signed neighbors in A       |           167 |           426 |       47 |              249 |           156 |       62 |       17 |
| Signed neighbors in B       |           149 |           415 |       50 |              254 |           151 |       57 |       19 |

For the 245 groups surviving the spelling screen, Narrow still gave 105 of 490
double approvals in A and 32 of 245 in B. Switching pairs averaged 12 and 5.
Signed neighbors from A gave 89 and 31. A position that readily accepts either
of two opposites also gives evidence of shared Mobility.

### A stricter reading

On inspecting the first results we found that cutting at punctuation can leave
fragments, for instance when a title ends in a period. A pair of fragments can
convey the same information. We also wanted a much stricter check on changes in
nuance. So we hid **all 90** B double approvals among 90 other comparisons drawn
by a digest and had eight new sessions review the shuffled pairs, two per item.
For S we now required two natural, complete sentences without a change in the
message, including its force. Grades agreed on 162 of 180 items.

**21 of 400** actual changes by Narrow passed all four readings, against **4 of
800** alternatives. The latter is an average of two per assignment of partners.
No initial rejection turned into two S grades in the sampled controls. The
stricter screen is a follow-up to the original one. It can miss good sentences
rejected on the first pass.

## When the original Meaning helps

Take the pair chosen by Narrow. Break down the [outcomes](choices.py) by the two
judgments about **that particular pair** in the original utterance. The column
for C counts proposals in either direction within each pair, including donors
with no displayed passage in B. The B columns count only the one selected donor
per group where a passage was available.

| Original reading in A         | Pairs | Confirmed +1 positions in C | Both S in B | All four S in B |
| ----------------------------- | ----: | --------------------------: | ----------: | --------------: |
| Both S                        |   204 |                 833 / 1,660 |     49 / 95 |         21 / 95 |
| Both S or C, excluding both S |   282 |               1,190 / 2,363 |    15 / 141 |         0 / 141 |
| Remaining                     |   334 |               1,150 / 2,778 |     2 / 164 |         0 / 164 |

Notice the first two rows. The chance of finding the new adjacency somewhere
else is about the same. But when the original exchange preserved what was said,
the new usage was far more likely to do so too. A decision about Meaning could
help a writer **choose when to attempt a rewrite**. Even in the first row it
often fails, including 27 of 95 with at least one X in B.

Giving the A judgments directly to the writer is less effective for choosing an
entire pairing. Use the weaker of two exchanges, preferring two S, then two
grades of S or C, then neither X, then the rest. Share credit for ties. In 267
groups all three choices tied, and in 20 another two tied. On the 123 unique
choices the judgments gave 1,043 confirmed followers against 1,054 for Narrow
and 1,050 from the B neighbors. On all groups the judgments gave 2,730.83
against 3,173 for Narrow.

In a further exploratory test each donor could pick its partner independently.
Choose a double S in A when one exists, sharing credit among ties, and keep
Narrow otherwise. That gave 3,169 confirmed followers, 72.33 double approvals
and 20.83 four-way approvals. The corresponding Narrow counts are 3,173, 66
and 21. We get a more useful distinction by separating what is safe to attempt
from the requirement to choose a word every time.

## A check without any agent judgments

Look for an [exchange in other Tatoeba components](independent.py) where two
linked English utterances differ in that word alone. Count a direct English link
or, in its absence, shared translations in at least two other languages. Direct
and indirect evidence can support the same pair in different rows. Members of a
linked component stayed together in the [corpus split](../corpus/tatoeba.md).

| Evidence | Groups with any | Distinct supported pairs | Selected by Narrow | Selected by A neighbors | Selected by spelling |
| -------- | --------------: | -----------------------: | -----------------: | ----------------------: | -------------------: |
| Direct   |              59 |                       67 |                 64 |                      57 |                29.67 |
| Indirect |             138 |                      184 |                162 |                     139 |                 83.5 |
| Either   |             148 |                      197 |                175 |                     150 |                85.83 |

The direct links amount to 1,109 linked row pairs, of which 1,105 used an
exchange picked by Narrow. Counting rows gives enormous weight to a few
exchanges. We prefer counting distinct pairs. Even then links only cover 148 of
410 groups, and are selective evidence that contributors associated the
utterances. Absence of a link leaves the exchange unjudged.

The [replay commands](README.md#reproduce) recompute the tables and check the
identifiers in [uses.tsv](uses.tsv), [books.tsv](books.tsv) and
[strict.tsv](strict.tsv) against the two displayed strings.
