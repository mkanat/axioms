# When just one word changes who acts

Read two versions of [glass01](prompts/glass.tsv).

> You in the badge pickup line, check **on** the volunteers before you pick up a
> map and a lanyard.

> You in the badge pickup line, check **whether** the volunteers before you pick
> up a map and a lanyard.

In one sentence the listener picks up a map. In the other the volunteers do. The
opening in the older wording runs through "before" and starts with either "Thou"
or "Ye". Each time, the writer has that opening and **one** modern source. It
gets no indication of which earlier word to look at.

| Earlier word in the request | After "Thou"                          | After "Ye"                        |
| --------------------------- | ------------------------------------- | --------------------------------- |
| on                          | thou pickest up a map and a lanyard . | ye pick up a map and a lanyard .  |
| whether                     | thee pick up a map and a lanyard .    | you pick up a map and a lanyard . |

These are the four actual continuations from **Scan**. All match the author
exactly. Now insert "in the green shirts" after "volunteers". Both versions give
the first row. The writer lost the distinction.

## What changed in the evidence?

Keep the [earlier pairing](../twins/) of "thou" with "ye" and "thee" with "you".
Call them groups 1 and 0. As in the [paper](../../../../../../symbols.md), use
an observed Mobility relationship as a new alignment. Here is our
[implementation](origins.py).

1. Find the group that went most often with "you" immediately after a given
   source word P. In BSB to ASV training, "on" went with group 0 in 33 of 35
   cases, "whether" with group 1 in four of five.
2. Collect occurrences of P followed by another source word E where "you" was
   **three to six** positions after P. Let a different P contribute if it led to
   the same immediate group. When E was "the", group 0 immediately after P
   predicted **group 1** farther away by 222 to 149. Group 1 immediately after P
   predicted **group 0** farther away by 117 to 37. These majorities help
   explain "thou pickest" and "thee pick". They do not explain the spelling.
   That step still works [inside the word](../README.md).
3. In an actual request look at all adjacent alphabetic pairs after the first
   "you" and starting at least three positions before the second. Require an
   immediate choice for P. Prefer the E with the most support even for the less
   represented immediate group, with at least two observations for each group.
   Resolve ties by the **closest** pair. Read the later group from step two even
   if the interval in the request is longer. Use the particular member
   appropriate to the first word of the opening.

In the longer version, "in the" tied both "on the" and "whether the", with 154
observations for the less represented group. It was closer. All 58 occurrences
of "in" immediately before "you" went with group 0. So Scan chose group 1
farther away in both versions. We [recounted the votes](evidence.py) and checked
all 1,728 pronoun decisions against the recorded outputs. See the
[numbers and two examples](results/evidence.txt).

## How often did the writer make the right distinction?

The [earlier matched questions](../twins/) became the pilot. Wording outside a
local three-word sequence varied considerably there. The previous procedure,
Joined, got all four pronouns right 25 times, with nine reversals. Scan got 49
with two reversals and selected a pair ending in "the" on 137 of 144
instructions.

We [fixed a new experiment](plan.md). Six other AI authors wrote
[72 sets](prompts.md) with just one word differing in the **entire** modern
source at each length. The difference was four, five or six positions before the
repeated word. Inserting four words moved it to eight, nine or ten. In half of
each author's sets the changed word was followed by "the". For the rest it was
"these", "those", "my" or "our". An additional third word should leave one of
the two roles as it was. For example, "check for" should agree with "check on".
This gives six modern instructions per set. The writers were asked to preserve
ordinary modern wording aside from the two pronouns and the required following
inflection.

Thirty-six fresh AI sessions read only masked modern instructions using
[this rubric](../twins/reading.md). No two members of a set appeared together.
Of [864 judgments](ballots.tsv), [863 agreed](results/reading.tsv) and one was
uncertain. All six instructions were confirmed by both readers for 71 of 72
sets. Keeping those 71 gave Scan exactly the same totals of right and reversed
pronouns.

**Right** requires all four pronouns in the main contrast. **Swapped** requires
getting both numbers exactly the wrong way round. **Both** counts right at both
lengths. **Unwanted** counts sets where the additional word change, intended to
preserve the role, changed at least one pronoun. These Near openings give the
whole target up to the repeat. Every row has 72 opportunities at each length.

| Method                                     | Short right | Swapped | Long right | Swapped | Both | Unwanted short | Unwanted long |
| ------------------------------------------ | ----------: | ------: | ---------: | ------: | ---: | -------------: | ------------: |
| Immediate neighbors (Letters)              |           0 |       0 |          0 |       0 |    0 |              0 |             0 |
| Joined                                     |           3 |       3 |          0 |       0 |    0 |              9 |             0 |
| Joined with four extra preceding positions |           2 |       1 |          3 |       4 |    0 |              6 |             4 |
| Scan                                       |          36 |       0 |          3 |       0 |    3 |              0 |             0 |
| Scan only the previous six                 |          41 |       0 |          0 |       0 |    0 |              0 |             0 |
| Earliest tied pair                         |           7 |       0 |          6 |       0 |    6 |              1 |             0 |
| Literal P E only                           |          13 |       6 |          1 |       2 |    1 |             33 |             3 |
| Omit P from its pooled votes               |          36 |       0 |          3 |       0 |    3 |              0 |             0 |
| Exchange order of P and E in training      |           2 |       1 |          0 |       0 |    0 |              0 |             0 |
| Read at the exact distance                 |          25 |       0 |          0 |       0 |    0 |              0 |             0 |
| Require different groups (Distinct)        |          39 |       0 |          3 |       0 |    3 |              0 |             0 |
| Always opposite to the immediate group     |          39 |       0 |          3 |       0 |    3 |              0 |             0 |

The balances matter. Scan got **all 36 short cases with "the" and none of the
other 36**. Every author supplied six and six. There were 12 successes at each
short distance, 18 with "before" and 18 with "after". The three long successes
all had "before", two at distance nine and one at ten. Scan never changed the
pronouns in the additional same-role comparison. It actually had the right ones
in 50 short and 36 long cases.

| Near                                            | Cases | Found the change in both contexts | Four pronouns | Also next word | Also six positions | Four whole endings |
| ----------------------------------------------- | ----: | --------------------------------: | ------------: | -------------: | -----------------: | -----------------: |
| Scan short                                      |    72 |                                39 |            36 |             22 |                 14 |                 13 |
| Scan long                                       |    72 |                                 3 |             3 |              2 |                  0 |                  0 |
| Supply position, either length                  |    72 |                                72 |            41 |             26 |                 18 |                 15 |
| Supply position and use Distinct, either length |    72 |                                72 |            72 |             46 |                 34 |                 27 |

In **Early** the writer receives only three target positions. Scan still reads
the complete source and gave the same 36 and three pronoun successes. Seven
short sets got all four complete endings. Where all four beginnings had already
gone wrong, it got the four pronouns in 11 of 28 short and zero of 38 long sets.
In dawn05 even a correct long distinction led to "for do" where the source and
reference had "for practice".

## The shortcut

Telling the writer **where** to look makes a very large difference. Distinct
compares how many pairs of observations support a correspondence between the two
groups in each order. It came to exactly the same decisions here as always
taking the opposite group. The authors used only "whether" and "if" for the
versions in which the group of people performed the action. They used five
different words for the others. There are ten different main word contrasts and
31 combinations also specifying E.

After examining the results we checked a still simpler shortcut. Only 61
alphabetic preceding words preferred group 1 immediately, against 237 preferring
group 0. If **any** eligible earlier P preferred the rarer group, choose group 0
at the repeat. Otherwise choose group 1. This got every pronoun right even
without the hint. It also makes clear why this exercise alone tells us so little
about how the writer uses order. In a [further comparison](order/) both possible
earlier words are present together in every source. A change in their order can
still require a different ending.

## Check outside the exercise

On actual BSB and ASV passages, consider a **single** "you" in BSB and exactly
one occurrence of any of the four forms in ASV. Predict its group from BSB
alone. This is a different task. Neither a target opening nor a choice of number
is given. A unique spelling need not ensure correspondence.

| Rule                       | Decisions out of 516 test cases | Right among decisions | Right after filling abstentions with training majority |
| -------------------------- | ------------------------------: | --------------------: | -----------------------------------------------------: |
| Training majority          |                             516 |                   195 |                                                    195 |
| Immediately preceding word |                             443 |                   424 |                                                    442 |
| Scan                       |                             323 |                   173 |                                                    211 |
| Distinct                   |                             308 |                   156 |                                                    201 |
| Opposite                   |                             326 |                   169 |                                                    205 |

Even among the 141 cases where Scan selected a pair ending in "the", it got just
71 against 122 for the immediate word with the same fallback. Only two test
cases had "before" or "after" immediately before "you". The new procedure does
poorly in ordinary passages.

## Reproduction

Run the [previous experiment](../twins/) first. The source files specify all six
modern variants and the older verb spelling. The [expander](inputs.py) writes
the two prescribed references. The masked judgments are saved and will be
rescored by the commands below.

```sh
p=ai/training/editions/write/repeat/roles/pivot
d=tmp/symbols/editions/write/repeat/roles/pivot
m=ai.training.editions.write
q=$m.repeat.roles.pivot
python3 -m "$q.run" pilot
python3 -m "$q.score" pilot
python3 -m "$q.natural" write
sha256sum --quiet -c "$p/before.sha256"
python3 -m "$q.read" prepare
python3 -m "$q.run" change
sha256sum --quiet -c "$p/issued.sha256"
python3 -m "$q.read" summary > "$d/reading.tsv"
python3 -m "$q.score" change
python3 -m "$q.natural" score
python3 -m "$q.evidence" > "$d/evidence.txt"
for f in "$p/results/"*; do cmp "$f" "$d/$(basename "$f")"; done
python3 -m "$m.compare" "$p/results/change.tsv"
python3 -m "$m.compare" "$p/results/length.tsv"
```

Inspect the [individual controls by author](results/change.tsv), the
[paired lengths](results/length.tsv), the [pilot](results/pilot.tsv) and the
[ordinary passages](results/natural.tsv). In the first table "found" is the same
diagnostic of Scan repeated for every method. "all_six" counts pronouns across
the main contrast and the additional unchanged-role check. The second table's
"all_twelve" requires them at both lengths.
