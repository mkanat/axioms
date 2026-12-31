# What if the words on both sides are identical?

Read the second "you" in these instructions from
[one author](prompts/march.tsv).

> You in the sound booth, save a copy of the current settings before you change
> the balance between the drums and the vocals.

> You outside the dressing room, wait on the bench while the dancers in line
> before you change into their costumes for the opening number.

"Before you change" occurs in both. **Who changes?** In the first it is the
listener. In the second it is the dancers. If the opening had said "Thou" or
"Ye" and continued up to "before", what comes next?

A writer using more distant positions gave these four endings, each from a
separate request. The only difference between the two openings supplied for a
given source was their first word.

```text
thou changest the balance between the drums and the vocals .
ye change the balance between the drums and the vocals .

thee change into their costumes for the opening number .
you change into their costumes for the opening number .
```

All four agreed with the author through End. This is a selected success. In **72
contrasts**, the same procedure gave all four pronouns correctly 25 times and
exchanged the roles of both numbers nine times. It got all four complete endings
right eight times.

These two modern instructions share only a few words. In a
[closer comparison](../pivot/) just one earlier word changes. Then we
[exchange two words](../pivot/order/) to keep even the full inventory of words
and their counts the same.

## How could the choice change?

The [prior experiment](../README.md) found two pairs of forms, "thou" with
"thee" and "ye" with "you". We asked which way to align the pairs. We used the
[paper's](../../../../../../symbols.md) comparison of signed positions. These
positions also gave the observations for writing.

1. Take all the sites in the paired training material where "you" began an
   eligible interval opposite a particular form. Collect the Masses one position
   before on the target side and one position after on the source side. Keep
   each observed in that position at least twice.
2. Count the positions in common. Grouping "thou" with "ye" and "thee" with
   "you" gave a total of [202 shared entries](results/aligned.tsv). Grouping
   them the other way gave 39. This alignment needs no grammatical labels.
3. In **Joined**, pool the training observations for forms that went together.
   The votes now come from positions **two to six away**, previous words in the
   visible rendering and following words in the modern source. For each training
   site, count how many of these positions agree exactly with the request. Use
   the largest number of simultaneous agreements for which one group leads with
   at least two sites. Require at least one agreement. Keep the earlier form if
   undecided.
4. Use the winning group's form compatible with the earlier word. If the opening
   gave "Thou", that leaves "thou" or "thee". Use the same
   [spelling and writing steps](../plan.md) as before.

In the booth example five sites supported retaining the earlier form and three
supported its partner at a depth of three positions. One such site, Genesis
28:14, agreed on "the" four positions before, "of" five before and "the" five
after. The dancer example gave eight against twelve at depth two. These common
short words were enough to change the decision. The
[actual agreements](results/evidence.txt) show why inferring that the writer
understands **who** changes would go too far.

## Controls

Six fresh AI authors each wrote [twelve contrasts](prompts.md) after we
[fixed the procedures](plan.md). The two sources in every contrast share the
entire immediate three-word interval. In each, the first and second "you" have
at least ten intervening words. **Near** supplies the target through the word
before the second "you". The writer gets a single request at a time, the whole
modern source and the supplied opening. There are no answers to choose from and
no indication of role.

Twelve other AI sessions, each seeing only modern sentences and masked
identifiers, [judged](reading.md) the intended roles. The two members of a
contrast were always in separate sessions. Both readings of all 72 subject
sentences agreed with the author. Of 144 readings of intended objects, 140
agreed and four were uncertain. In 69 contrasts all four readings confirmed the
intended roles. We kept all 72 in the main comparison. See the
[ballots](ballots.tsv) and [counts](results/reading.tsv).

**Differ** counts contrasts in which each number gave different answers for the
two contexts. **Right** requires all four pronouns, **Swapped** requires all
four pronouns exchanged between the two contexts, and **Two**, **Six** and
**Whole** require all four renderings exactly through that point. Some
procedures can make the correct choice in one number and the opposite choice in
the other.

| Near, 72 contrasts                        | Differ | Right | Swapped | Two | Six | Whole |
| ----------------------------------------- | -----: | ----: | ------: | --: | --: | ----: |
| Both immediate neighbors (Letters)        |      0 |     0 |       0 |   0 |   0 |     0 |
| All twelve positions (Row)                |     18 |    12 |       4 |   7 |   3 |     3 |
| Each position counted separately (Column) |     12 |    10 |       1 |   8 |   5 |     5 |
| Ten more distant positions (Outside)      |     27 |    15 |       5 |  10 |   4 |     4 |
| Outside, reverse distances on each side   |     20 |     6 |      11 |   6 |   3 |     2 |
| Outside, swap sides                       |     18 |     5 |       7 |   4 |   3 |     3 |
| Joined                                    |     34 |    25 |       9 |  18 |  10 |     8 |
| Joined with all twelve                    |     31 |    22 |       9 |  14 |   6 |     5 |
| Joined with previous positions only       |     32 |    25 |       7 |  17 |   9 |     8 |
| Joined with following positions only      |     37 |    23 |      14 |  13 |   4 |     4 |
| Joined, reverse distances on each side    |     35 |    17 |      18 |  17 |   7 |     5 |
| Joined, swap sides                        |     25 |     9 |      16 |   8 |   5 |     5 |
| Group the forms the other way             |     40 |     0 |       0 |   0 |   0 |     0 |

The [earlier local procedure](../README.md) necessarily makes the same choice in
both contexts given identical immediate evidence. In the other direction,
changing the order of the ten more distant positions cost Joined many correct
contrasts, even though one order control still did about as well on **Two**.
Looking just before the repeat worked at least as well as looking both ways on
the pronouns.

### How much does joining the evidence help?

Four correct pronouns can be quite dependent here. Joining the evidence makes
the choice to keep or change the prior form **identical for the two numbers** in
each Near context. Even guessing between the two roles once per context and
applying that guess to both numbers would give an expected 18 correct and 18
swapped contrasts.

A further control follows directly from the
[counts by number](results/contrast.tsv). For the singular alone, Outside got
both roles right 29 times and both swapped 13 times. For the plural alone it got
27 and 15. If we simply apply the singular decision to both numbers, that gives
**29 right and 13 swapped** on the four-pronoun test. Using the plural for both
gives 27 and 15. Joined gave fewer swaps and fewer correct contrasts than
either. These comparisons support looking farther afield and paying attention to
order. They do little to establish an advantage from adding together the votes
for aligned forms.

## What survives an earlier mistake?

In **Early** the writer receives just three positions and supplies its own
intervening words. The checks on the later position start where the writer
actually reached the repeat. Whole checks the entire issued text.

| Joined                                     | Contrasts | Right | Swapped | Two | Six | Whole |
| ------------------------------------------ | --------: | ----: | ------: | --: | --: | ----: |
| Near, confirmed by all readings            |        69 |    24 |       8 |  17 |  10 |     8 |
| Near, "before"                             |        24 |     7 |       3 |   6 |   4 |     3 |
| Near, "after"                              |        24 |     4 |       3 |   4 |   3 |     3 |
| Near, preceding word can be a noun or verb |        24 |    14 |       3 |   8 |   3 |     2 |
| Early, all                                 |        72 |    24 |      10 |  17 |  10 |     1 |
| Early, all four beginnings already wrong   |        29 |     8 |       4 |   6 |   2 |     0 |

Even the strongest family includes failures. In [prism12](prompts/prism.tsv) the
writer issued "the make thee choose" for a car make the listener chooses and "if
the kiosks make thou choosest" for kiosks compelling the listener to choose.
Both plural replies made the corresponding mistake. Three positions after the
pronoun supported each wrong decision. The following positions can mislead.

Several authors used the same three-word sequences. In a further
[check](evidence.py) we collected each distinct sequence's tally of right minus
swapped. Of 40 sequences, Joined was positive for 16, negative for five and tied
for 19. The corresponding positive and negative counts were 11 and four for
Outside, 18 and three for Joined with only previous positions, 12 and nine with
reversed distances and eight and eleven with sides exchanged. The templates,
shared authors and small number of different cases limit these conclusions. Even
a perfect match here would establish little about preserving an assertion in a
more general restatement.

## Reproduction

Run the [previous experiment](../README.md) first, then run these commands at
the repository root. The masked inputs can be recreated and the existing
judgments rescored. New readers might give different judgments.

```sh
p=ai/training/editions/write/repeat/roles/twins
d=tmp/symbols/editions/write/repeat/roles/twins
m=ai.training.editions.write
sha256sum --quiet -c "$p/before.sha256"
python3 -m "$m.repeat.roles.twins.run" pilot
python3 -m "$m.repeat.roles.twins.read" prepare
python3 -m "$m.repeat.roles.twins.run" matched
sha256sum --quiet -c "$p/issued.sha256"
python3 -m "$m.repeat.roles.twins.read" summary > "$d/reading.tsv"
for s in pilot matched; do python3 -m "$m.repeat.roles.twins.score" "$s"; done
python3 -m "$m.repeat.roles.twins.evidence" > "$d/evidence.txt"
for f in "$p/results/"*; do cmp "$f" "$d/$(basename "$f")"; done
python3 -m "$m.compare" "$p/results/contrast.tsv"
```

The [pilot](results/pilot.tsv) and [new cases](results/matched.tsv) retain each
role separately. The [four-way counts](results/contrast.tsv) also include the
other controls in the [plan](plan.md). See the
[initial repeat study](../../README.md) for the natural-passage comparisons and
the [main study](../../../README.md) for a less constrained task.
