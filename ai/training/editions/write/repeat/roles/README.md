# An earlier word can help write an unseen spelling

Take the following modern instruction, written by an independent agent for the
[new comparison](prompts.md).

> You practicing layups at the far end, keep an eye on the rim while you dribble
> in from the top of the key.

Supply the same instruction through "while", changing just its first word to
"Thou" or "Ye". The writer using **Letters** completed the two requests as
follows.

> thou dribblest in from the top of the key .

> ye dribble in from the top of the key .

Neither "dribble" nor "dribblest" occurs in any of the six training editions.
The writer sees the modern spelling **in the given source** and has to make the
older form. Both endings match their independently supplied references. This
selected success shows a local operation. With just "Thou practicing layups"
given, the earlier part of the reply went badly wrong.

> thou practicing layups at the uttermost parts of the end , keep an eye upon
> the brim while thou dribblest in from the top of the key .

## How did the writer get there?

Use the [same passage alignment](../../procedure.md), with BSB wording as source
and ASV wording as target for the training examples. There are no supplied
roles, verb lists or instructions to add particular letters. We designed the
following decision rules after the [first repeat study](../README.md). We used
the first 96 controlled instructions for development. We
[fixed this test](plan.md) before examining the six additional sets totaling 288
instructions.

1. **Learn alternatives for an earlier rendering.** When a source word appears
   twice, what target forms appear at those two positions? Count first words of
   aligned intervals in both orders. Keep two different forms that are each
   other's most frequent other form, with two witnesses and no ties. For "you",
   training gave "thou" and "thee" in 222 passages, "ye" and "you" in 154.
2. **Check local Mobility.** For "Thou" the earlier observation leaves "thou"
   and "thee" to distinguish. Among all aligned occurrences, check "while"
   immediately before on the target side and "dribble" immediately after on the
   source side. If these fail together, try the sites satisfying either. Two of
   two matching sites gave "thou". For the "Ye" version the same rule gave
   insufficient evidence and retained "ye".
3. **Move the origin to the chosen form.** What spellings followed "thou" where
   a modern word followed "you"? If there are at least two witnesses and a
   unique winner for this exact source word, subject to a shared beginning, take
   that continuation. There was no such evidence for "dribble".
4. **Use letters as the symbols.** Align the longest equal beginnings of other
   such pairs with at least two initial letters in common. Record how the
   remaining endings changed. Try to match as many final letters of the new word
   as possible, down to none. Each distinct, unambiguous source spelling other
   than the requested word can supply one observation. A change must apply to
   the actual ending, leaving at least two initial letters. Here 18 of 26
   observations matching the last letter supported "dribblest". Witnesses
   included "rule" to "rulest" and "gave" to "gavest". For "ye", 23 of 23
   supported leaving the spelling alone.
5. **Resume writing.** Use the newly supplied words as origins for the ordinary
   writer all the way to End.

The [paper](../../../../../symbols.md) treats a word as one Mass but also allows
comparisons of the letters themselves. Here we tested an implementation of that
change of scale. The [letter operations](matrix.py) and
[decision sequence](run.py) use the same rules for every repeated word in the
natural passages. Longer intervals can make the first aligned word a poor guide
to which positions really correspond.

## Try a request

After [preparing the English data](../../../../corpus/editions/README.md), run
from the repository root. The [demonstration](demo.py) compiles its own writers
in a temporary folder. It uses the source wording up to the second "you" as the
supplied opening with just the first "you" changed. Add --early to keep only
through two positions past the first occurrence.

```sh
python3 -m ai.training.editions.write.repeat.roles.demo bsb asv \
  'You practicing layups at the far end, keep an eye on the rim while you dribble in from the top of the key.' \
  you thou ye
```

The last two arguments are alternative **earlier** words to supply. You can use
another repeated source word and other first forms instead. A pair of discovered
partners is needed for the extra spelling step. The final two outputs also try
[wider positions](twins/). One of those choices loses the distinction in this
very example. Add --align to compare [earlier words](pivot/) and
[repeated intervals inside the source](pivot/order/README.md#try-both-orders).

## How often did it work?

The six new [authors](prompts.md) each supplied 24 subject instructions and 24
with the second "you" as object. We gave them no samples or output from the
prior experiments. The older versions change only the first word, the later
pronoun and, for subjects, the immediately following singular verb. There are at
least ten intervening words. In **Near**, only the first word differs between
the two openings. Each cell requires exact answers in the right order for
**both** supplied openings. The reference after the second "you" stays
deliberately close to the modern wording.

| Near, 144 cases apiece                       | Both subject pronouns | Both subject pronouns and verbs | Both object pronouns | Both objects and next words |
| -------------------------------------------- | --------------------: | ------------------------------: | -------------------: | --------------------------: |
| Base                                         |                     0 |                               0 |                    0 |                           0 |
| Recur as in training (Memory)                |                     0 |                               0 |                  140 |                          91 |
| Repeat prior form (Carry)                    |                   144 |                              12 |                    0 |                           0 |
| Earlier form then Letters                    |                   144 |                             106 |                    0 |                           0 |
| Partner then Letters                         |                     0 |                               0 |                  144 |                         144 |
| Preceding position then Letters              |                   127 |                              93 |                   60 |                          60 |
| Following position then Letters              |                   141 |                             103 |                   91 |                          91 |
| Both positions then ordinary writing (Local) |                   125 |                              12 |                  116 |                          74 |
| Unrestricted following word (Adjacent)       |                   125 |                              16 |                  116 |                         105 |
| Direct lookup with shared beginning          |                   125 |                              32 |                  116 |                         116 |
| Only other spellings                         |                   125 |                              71 |                  116 |                         116 |
| Direct plus pooled endings                   |                   125 |                              90 |                  116 |                         116 |
| Letters                                      |                   125 |                              91 |                  116 |                         116 |

The ordinary writer receives identical local evidence and cannot distinguish the
pair. The earlier form alone solves all the subject pronouns by construction.
Its partner alone solves all the objects. Letters got both pronouns right in 241
of 288 cases, with zero exact reversals. Using the following neighbor alone got
232, with a different balance between roles. The direct lookup takes a following
spelling identical to the source or sharing the first two letters, with a unique
win by at least two observations. The spelling methods retain the original
following word if they cannot support a change. This helps particularly on the
object cases.

### Unseen forms

Here both pronouns **and both following verbs** must be right. Pooled skips the
search over the number of matching final letters, taking all applicable changes
at once. A word ending can still be necessary for a particular change to apply.

| Near subject pairs                                                             | Eligible | Letters | Pooled |
| ------------------------------------------------------------------------------ | -------: | ------: | -----: |
| All                                                                            |      144 |      91 |     90 |
| Everyday verb task                                                             |       72 |      46 |     52 |
| Less common action task                                                        |       72 |      45 |     38 |
| At least one required pronoun and verb absent as a pair in target training     |       95 |      55 |     53 |
| At least one ordered combination of earlier pronoun and later two words absent |       99 |      55 |     57 |
| Required singular verb absent in target training                               |       92 |      52 |     50 |
| Required singular verb absent across six editions and visible input            |       91 |      51 |     49 |
| Also modern verb absent across six training editions                           |       53 |      34 |     27 |

Generalizing a change from **other spellings** helped here. Evidence for
preferring a deeper matching ending is mixed. Pooled wrote "dribbleest". Letters
also goes astray. In studio21 it applied the change in "were" to "wert" and
"are" to "art" to the end of "score", writing "thou scort" where the assigned
form was "thou scorest". Two of five similar endings supported this mistake.
Exactness can also penalize reasonable alternatives to the author's wording.

Some instructions call for the same word. In a [further check](evidence.py) we
collapsed the 91 unseen cases to 70 distinct desired spellings. Both agreements
came out right at least once for 46 spellings and every time for 42. The 53
cases where the modern spelling also was absent include 45 distinct desired
spellings, with corresponding counts 32 and 28. See the
[actual words and witnesses](results/evidence.txt).

### Longer writing

The next six and whole ending are also exact on both requests simultaneously. In
**Early** the writer receives three positions and writes the intervening words
itself. A wrong beginning means the words before the repeat differ from the
authored version in both drafts. For local comparisons we continue reading at
the writer's actual position. A skipped second position counts as a miss.

| Letters                          | Pairs | Pronouns | Plus next word | Six | Whole |
| -------------------------------- | ----: | -------: | -------------: | --: | ----: |
| Near subjects                    |   144 |      125 |             91 |  58 |    38 |
| Early subjects                   |   144 |      124 |             90 |  58 |     9 |
| Early subjects, wrong beginnings |   107 |       91 |             66 |  42 |     0 |
| Near objects                     |   144 |      116 |            116 |  79 |    58 |
| Early objects                    |   144 |      121 |            121 |  84 |    16 |
| Early objects, wrong beginnings  |   102 |       87 |             87 |  62 |     0 |

Simply copying the modern text after the two decisions raises the two Near whole
counts to 91 and 116. The authoring instructions guarantee that copying is
appropriate there. In audio13 the writer misread "before you splice" as "before
thee splice" and went on to write "the two taketh" for "the two takes". The
[matched experiment](twins/) makes the local ambiguity more demanding.

## How does this transfer to ordinary passages?

On [the earlier Near questions](../README.md) across all 30 directions, a
reciprocal partner was available in 1,557 of 2,941, including 141 of the 148
cases where the source word was "you". The new methods retain Base when no
partner is available. These are exploratory comparisons on the same test answers
as before. We omit the three requests with no positions left even for the whole
ending here. There is no assigned verb or intended pronoun in the writer's
input.

| Method  | Next / 2,941 | Two / 2,902 | Six / 2,342 | Whole / 2,941 | Next on "you" / 148 | Six on "you" / 119 |
| ------- | -----------: | ----------: | ----------: | ------------: | ------------------: | -----------------: |
| Base    |        1,762 |       1,406 |         512 |           418 |                  63 |                 13 |
| Memory  |        1,861 |       1,486 |         553 |           454 |                  80 |                 23 |
| Local   |        1,795 |       1,426 |         520 |           425 |                 117 |                 26 |
| Direct  |        1,795 |       1,396 |         516 |           417 |                 117 |                 30 |
| Letters |        1,795 |       1,399 |         519 |           420 |                 117 |                 30 |

Memory remained better on the general task. With "you", Letters gained 56 next
words and lost two against Base. The web to asv direction contributed 54 of
these 148 opportunities, with 49 correct against 25. These versions are closely
related. The earlier-to-current and current-to-earlier directions do not offer
the same opportunity to use old forms. Over the full 2,902, Letters recovered
just three more pairs than Direct. A restricted grammatical exercise is weak
evidence for general sentence construction.

## Reproduction

Run the [repeat study](../README.md) first, then use these commands from the
repository root.

```sh
p=ai/training/editions/write/repeat/roles
d=tmp/symbols/editions/write/repeat/roles
m=ai.training.editions.write
sha256sum --quiet -c "$p/before.sha256"
python3 -m "$m.repeat.roles.run" pilot dev new test
sha256sum --quiet -c "$p/issued.sha256"
for s in pilot dev new test; do python3 -m "$m.repeat.roles.score" "$s"; done
python3 -m "$m.repeat.roles.evidence" > "$d/evidence.txt"
for f in "$p/results/"*; do cmp "$f" "$d/$(basename "$f")"; done
python3 -m "$m.compare" "$p/results/new.tsv"
python3 -m "$m.compare" "$p/results/test.tsv"
```

The [pilot](results/pilot.tsv) and [new cases](results/new.tsv) keep the counts
by author. The [development](results/dev.tsv) and
[test openings](results/test.tsv) keep them by direction, with paired gains and
losses for Letters. The issued records contain the original and new forecasts,
questions and decision traces. The demonstration and the selected examples came
after the test.
