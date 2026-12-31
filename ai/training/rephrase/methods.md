# How to learn and place an exchange

[Similarity from Symbols](../../symbols.md) gives us Mass, ordered positions,
Start and End, comparing Collections of symbols, and using a tentative match to
align further observations. We chose the limits, comparisons and tie rules below
to turn those ideas into a reproducible experiment. We took no initial
dictionary, grammar, translation pairs or lists of English contractions.

## Exchange two nonempty intervals

Let `L` and `R` be complete ordered sequences. Write both observations as

```text
Start  L  X  R  End
Start  L  Y  R  End
```

The distance between the left and right endpoints can change. Store the whole
frame, retaining both sides in the same observation. The training algorithm
folds case, counts punctuation as positions and allows intervals of one to three
consecutive tokens beginning with letters. At least three other such tokens must
remain. Either side of the frame can be empty. This admits Start as a neighbor
on the left and End on the right.

[Discovery](exchanges.py) fixes the start position and removes the interval from
each row. Equal remainders give equal frames because the position of the cut is
also fixed. Keep frames with two to four distinct occupants. Repeated copies
give one vote. Require the first tokens of `X` and `Y` to differ and their last
tokens to differ. Otherwise the shared edge belongs to the frame. Keep pairs
with at least three such frames anywhere in the training text. Count complete
frames again by immediate ordered neighbors so we can ask where the exchange has
been seen.

For each pair record the number of shared frames $c$ and the total occurrence
counts $a$ and $b$ of its members anywhere, including short texts and repeated
rows. We call

$$
q = \frac{c}{a + b - c}
$$

**coverage**. This deliberately discounts a pair that shares many frames but
usually appears elsewhere. It differs from the fraction of distinct frames
shared because the denominator includes repeated appearances and the numerator
excludes crowded frames.

Take the original utterance and try all the learned exchanges, in both
directions, wherever a whole occupant occurs. We use the following rules in
[the generator](run.py).

| Rule               | Which offers are eligible and which wins?                                                                             |
| ------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `bare`             | Most shared frames.                                                                                                   |
| `free_count`       | Most shared frames after the capitalization check below.                                                              |
| `free_coverage`    | Greatest coverage without the capitalization check.                                                                   |
| `free`             | Greatest coverage after the capitalization check.                                                                     |
| `free_other`       | Greatest coverage among distinctly spelled alternatives.                                                              |
| `free_other_count` | Most shared frames among the same alternatives.                                                                       |
| `shared`           | As `bare`, but require at least one shared frame with the proposed immediate neighbors.                               |
| `position`         | Most shared frames with those neighbors.                                                                              |
| `case_coverage`    | As `free`, but require the shared frame with those neighbors.                                                         |
| `case_apart`       | Same requirement, maximizing $c/(1+t)$ for $t$ rows using both occupants in disjoint intervals.                       |
| `guard`            | For each possible source interval, require the preferred `free` partner to have appeared between these two neighbors. |
| `licensed`         | Allow any `free` partner previously seen in that position.                                                            |
| `mirror`           | As `licensed`, but check the neighbors in opposite order.                                                             |

The last three rules use [a separate index](transfer.py) of the positions of the
proposed replacements. A witness for the replacement alone suffices here.

**Capitalization check.** Call a word normally capitalized when it begins with
an uppercase letter more often than otherwise in noninitial positions. Avoid
changing a pair containing such a word unless the shorter interval's entire
spelling occurs in order in the longer, counting letters alone. This includes
`I am` and `I'm`, but also allows bad choices. For the distinctly spelled
alternatives we require only alphabetic tokens, no normally capitalized words,
no word in common and neither full spelling contained in order in the other.
Some such words still have letters in common.

For coverage ties take the higher shared count. For a shared count tie where the
local count is available take the higher local count. For local count ties take
the higher total count. Residual ties keep the first encountered offer. Scan
left to right, shorter intervals first. Alternatives for an individual source
are ordered by spelling in the unrestricted comparison. The controls in
[the study](study.py) include further combinations of the same priorities.

## Change the distance by inserting or deleting

The paper's `the fox` and `the quick brown fox` example also allows an **empty**
interval. In [optional.py](optional.py) compare each distinct training row to
the set of complete rows remaining after removing one to three words at a time.
Keep three other words as above. Every verified removal also licenses the
reverse insertion. This search keeps all such witnesses regardless of how many
other alternatives that gap admits. Only intervals observed as optional in three
or more places are used.

The local count is the number of removal sites with this full interval and this
pair of immediate neighbors in distinct rows, counting separate sites in one row
separately. The global count sums across neighbors. Always require at least one
local observation for the basic insertion and deletion comparisons. Prioritize
either local count (`optional`) or global count (`optional_global`), then use
the other count. `optional_count` uses only the global count, leaving ties to
the first location encountered. `rest` removes the most frequent optional
interval before ranking by local count.

For a joint decision, measure how often an interval of a given length and its
absence fit _this particular pair of neighbors_. Count uses of the occupied gap,
uses of the empty gap, and verified removals with these neighbors. Calculate
coverage with these three quantities as $a,b,c$. This time $c$ must be at least
three **locally**. The [joint rule](compose.py) compares that coverage against
the `free` exchange's coverage. For `dominant`, allow only the most widespread
optional interval found in the corpus to compete with the nonempty alternatives.
For `either`, let all optional intervals compete. Prefer more global evidence,
then more local evidence, if fractions tie.

For a second change, take `either` and protect its replacement. Test the same
rule on the revised utterance (`second`) or choose a disjoint second position on
the original (`fixed`). Translate positions past the first edit by its change of
width. A blank exactly where a deletion just occurred is protected too. An edit
can touch the first one at an edge. `repeat` writes the revised second choice
only when its coverage reaches one quarter. We tested both applying a second
change and stopping because a plausible second change can still spoil a good
first answer.

## Let word positions teach changes of letters

For each nonempty exchange, align the two Masses as sequences of letters,
apostrophes, hyphens and spaces. Remove the longest common beginning if one
exists. Group the two remaining endings by the other beginnings observed to
support that change. Thus `everybody` and `everyone` give the endings `body` and
`one` with beginning `every`.

[Spelling transfer](families.py) applies each paired ending to any nonempty
beginning for which both resulting one-to-three-word forms occur separately at
least three times. Require both outer words to change as before, so an unchanged
word cannot pad the beginning and count as a new example. Require at least two
other beginnings. Leave out the exact beginning being tested when computing
either the total number of sibling frames or their mean coverage, giving every
other beginning equal weight in the latter. Choose by mean coverage (`spelling`)
or sibling frame count (`sibling_count`). `placed` also requires a literal
witness for the proposed replacement between these neighbors. `unseen` excludes
exchanges for which a literal substitution in any complete training row, even a
short row or a crowded frame, produces another training row. We audit the same
absence in the unrestricted run.

This withholds a particular correspondence from the score. Both forms occurred
in training. The mere fact that a wider family is used elsewhere is itself
evidence the generator can use.
