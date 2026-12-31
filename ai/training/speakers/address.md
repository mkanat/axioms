# Learning a form of address through a third speaker

[Back to speaker positions](README.md)

Suppose B has just spoken, A starts “I thank”, and the training record never put
A and B next to each other. What word can we supply? The main comparison gives
the writer only the two speakers' opaque IDs and the visible opening. It has no
words from B's preceding turn.

## How to find the two words

Make one row per turn immediately following another identified speaker, without
an intervening note. There were **493,842** such switches in the 2015–20
training record. The order of identities gives one origin, with the previous
speaker at −1 relative to the current one. Start gives another origin inside the
turn.

1. For each second Mass, count what occurs one position before it.
2. Find the second Mass with the largest count for its runner-up. That is `hon`.
   Its first column is almost completely filled by `my` and `the`.
3. Find every other second Mass with the same two leaders, at least 1,000
   occurrences of each. There are two more.

| Position 2 | `my` at 1 | `the` at 1 | All at 1 |
| ---------- | --------: | ---------: | -------: |
| hon        |    16,539 |     14,045 |   30,667 |
| right      |     4,391 |      3,080 |    7,560 |
| noble      |     1,699 |      4,627 |    6,364 |

This is a use of
[alignment by Mobility](../../symbols.md#alignment-by-mobility). Three
second-position Masses share a pair of unusually frequent occupants at −1. We
can now use those occupants to align _speakers_.

## From the words to the people and back again

Keep every pair of speakers with one of the six starts in the table. For each
pair keep its more frequent choice, abstaining on ties. Pool the two speaking
orders for the main test. Of 28,372 pairs with evidence, 3,194 supplied both
directions. The two orders agreed in 2,953, disagreed in 199 and had a tie in at
least one direction in 42. The [directional checks](results/test.address.txt)
also keep only instances where A and B each followed C, or C followed each of
them.

Now take training pairs A,B with a known choice and find a third person C paired
with both. Align on C. What word occurs on A,B when we know the other two
choices?

| A,C | B,C | A,B uses `my` | A,B uses `the` | Vote    |
| --- | --- | ------------: | -------------: | ------- |
| my  | my  |       314,082 |         10,142 | my      |
| my  | the |        10,142 |        140,822 | the     |
| the | my  |        10,142 |        140,822 | the     |
| the | the |       140,822 |         91,782 | abstain |

Each count is an ordered triple of distinct identities. A triangle can
contribute at each of its three origins and in both orders. The repeated numbers
follow from that symmetry. Counts are descriptive and the rows overlap. Keeping
at most one example per ordered pair in each row still gives the same votes. The
rule requires at least 100 observations and a three-to-one preference. Give one
vote to each distinct C, then use the more frequent word. With no preference,
keep the ordinary completion.

To write, find **other** columns with the same two leading occupants. Keep
openings of one to six Masses followed by both words at least 100 times each and
together in at least 80% of their rows. This finds 25 openings, including
`does`, `i thank`, `i am grateful to` and `it is a pleasure to follow`. The
73,600 supporting turns are disjoint from those that supplied the initial pair
relationships. Every held occurrence counts, including those continued with
neither word. The ordinary completion is the most frequent follower across all
training matches. Both procedures end up choosing between just two Masses here.

After choosing one, keep the rows witnessing the entire text so far, take the
most frequent next Mass and repeat through six positions or End. These
continuations are previously observed wordings. The transfer being tested is to
a new pair of people.

## What transfers to a new pair?

In [2022 through July](results/test.address.txt) 7,826 of 54,053 switches
matched one of the prompts. Across those 7,826, the next Mass was correct 4,875
times with the ordinary completion and 6,030 times using shared people. Restrict
the rest of the comparison to **3,954** turns where the two speakers never
occurred in adjacent turns in either order at a training switch. That gives
2,939 distinct pairs. In 302 turns the next Mass was neither `my` nor `the`.

| Exact continuation | Eligible turns |       Ordinary | Using shared people | Also applying the rule a second time |
| ------------------ | -------------: | -------------: | ------------------: | -----------------------------------: |
| One position       |          3,954 | 2,423 (61.28%) |      2,940 (74.36%) |                       3,056 (77.29%) |
| Two                |          3,954 |          1,044 |               1,549 |                                1,664 |
| Four               |          3,953 |            486 |                 998 |                                1,103 |
| Six                |          3,870 |    141 (3.64%) |         314 (8.11%) |                          349 (9.02%) |

The initial vote was decisive on 2,441 turns. Across all 3,954 turns it changed
791 misses into hits and 274 hits into misses. The gain of 13.08 percentage
points had delete-one-group standard errors of 1.35 points by current speaker,
1.29 by preceding speaker and 0.92 by debate section. Those are separate
sensitivity checks. The groups overlap.

For example, the ordinary proposal after “I thank” was “the hon. gentleman for
his”. A `my` decision changed that to “my hon. friend for his”. These are
**forecasts**. One word can be right and the next wrong.

- At zero-based test row 294, there was just one shared person with two `my`
  choices. The forecast matched the first five positions. The record has `her`
  at the sixth, where the writer chose `his`.
- At row 873, fifteen such people voted the same way. Three shared people with
  two `the` choices abstained. The record has “the Foreign Secretary”. Even the
  ordinary forecast got only the first position right before diverging.

These are the first win and loss after a change for the most frequent training
prompt. The [traces](results/test.address.txt) also give rows 602 and 959 for
the recursive choice. Counts of supporting people do not guarantee that the
observed relationship applies to this instance.

## Applying the same rule again

The direct comparison abstained on 1,513 turns involving 1,048 previously unseen
pairs. There may still be a way to align A and B.

1. Take a person C with a known choice on A,C and no choice on B,C.
2. Look for another person D with known choices on B,D and D,C. Exclude D if A,D
   is known. All four people must be distinct.
3. Use the same table to infer B,C from the votes of these Ds. If the result is
   decisive, use it with the witnessed A,C choice to cast one vote for A,B.

This restricts the evidence to paths with neither shorter connection in the
initial table. In a stricter check even a prior adjacent switch without a usable
choice forbids a shorter connection.

| Previously unresolved cases              | Turns | Ordinary | Second application | Swap A and B | Stricter |
| ---------------------------------------- | ----: | -------: | -----------------: | -----------: | -------: |
| All                                      | 1,513 |      977 |              1,093 |        1,094 |    1,084 |
| No common person with two usable choices | 1,305 |      855 |                943 |          945 |      936 |

The second use made a decision on 666 turns, including 538 without a usable
shared person. All others kept the ordinary word. As another comparison,
widening the original search for the pair of Masses from position one to
positions one through six gave 3,038 next-position hits across the same 3,954
turns. That wider search can include the very rows used to discover prompts.

### One complete inference

Take test row 602, with speaker A (`s1657`) following B (`s1736`) on 6
January 2022. They had no common person with a usable choice on both sides.
These three training rows suffice for one of the votes. Row numbers start at
zero within the split. The table keeps the actual speaking order.

| Training row | Previous speaker | Current speaker | First two Masses |
| -----------: | ---------------- | --------------- | ---------------- |
|       393349 | A (`s1657`)      | C (`s0114`)     | my hon           |
|       349160 | D (`s0937`)      | C (`s0114`)     | my right         |
|       466455 | B (`s1736`)      | D (`s0937`)     | my hon           |

Align on D. Both observed choices are `my`, so the table proposes `my` for B
with C. Align on C. The observed A with C choice is also `my`, giving one vote
for `my` between A and B. Neither A with D nor B with C had switched speakers
directly in training.

Ten people in C's position voted `my` and one abstained. After `i thank`, the
proposal `my hon . friend for his` matched all six Masses. In row 959, the first
corresponding loss, nine people voted `my` and two abstained. The actual
continuation began `the minister`.

The [reader for source rows](pairs.py) can show the observations directly after
[preparation](README.md#reproduce).

```python
from ai.training.speakers.pairs import exchanges

for turn in exchanges("train"):
    if turn.row in {393349, 349160, 466455}:
        print(turn.row, turn.previous, turn.speaker, turn.words[:2])
```

## Does it matter which person supplied a word?

The people have unequal numbers of appearances and unequal tendencies to say
`my`. Hold fixed the common people available to A and B and the two word counts
for each speaker on that set. Assign B's words to the common people in all
possible ways.

If A has $a$ relationships marked `my` and B has $b$ among $n$ common people,
exactly $\binom{a}{j}\binom{n-a}{b-j}$ assignments put `my` on both sides for
$j$ people. [The calculation](pairs.py) includes the fallback on ties. Most
cases cannot change under this check, for example when there is a single shared
person. The totals below include only cases where a different assignment can
change the actual prediction.

| Comparison         | Changeable cases | Correct | Expected after reassignment |
| ------------------ | ---------------: | ------: | --------------------------: |
| Direct             |              436 |     341 |                      186.00 |
| Second application |              155 |     128 |                       59.26 |

For the second application, the test permutes inferred choices among the
eligible people in C’s position at the outer step. It keeps the volumes and the
inner decisions fixed. Across **all 3,954 turns** with new pairs, the direct
permutation expectation was 2,785.00 against 2,940 actual hits. Much of the
difference from the ordinary 2,423 therefore remains even when the identities
inside shared sets are scrambled.

Other controls ask whether the prompt, its author or the preceding speaker was
sufficient.

- Restrict the ordinary choice to past uses of the prompt by this speaker. That
  gave 2,429. Restrict instead to the same preceding speaker and it gave 2,425.
  Matching the recent speaker order gave 2,391.
- Use only shared people C whom A and B had both immediately followed. That gave
  2,601. When C had immediately followed each of them, the result was 2,880.
  Each direction can supply evidence.
- Keep one eligible turn per new pair. Hits rose from 1,807 to 2,183 of 2,939.
  With no shared training debate section at all, hits rose from 958 to 1,087 of
  1,558. The latter subset includes speakers absent from training.

Finally, hold the **entire prompt** fixed, together with the group in each row
below. Keep groups with two or more different pairs. Average percentages with
each group counted once. The last column gives the expectation when the
third-person decisions are permuted among turns within the group.

| Same prompt and ... | Groups | Turns | Ordinary | Shared people | Permuted |
| ------------------- | -----: | ----: | -------: | ------------: | -------: |
| Current speaker     |    612 | 2,385 |   61.33% |        74.76% |   65.96% |
| Previous speaker    |    687 | 2,372 |   60.58% |        74.67% |   66.51% |
| Debate section      |    691 | 2,069 |   59.44% |        73.31% |   62.95% |

## When does it fail?

The gain concentrates in conventional forms of address. On new pairs in the
Commons it was 1,595 to 2,101 of 2,757. In the Lords it was 828 to 839 of 1,197.
After `i thank`, it was 834 to 1,075 of 1,426. After `i welcome`, it **fell**
from 133 to 105 of 199. A welcome can concern a decision as easily as a person.

Two retrospective checks explain the limitation.

- When the position _after_ the unknown word actually held one of the three
  anchors, hits rose from 1,343 to 2,098 of 2,635. Elsewhere they fell from
  1,080 to 842 of 1,319.
- When the complete opening and up to six following positions were absent from
  the training switches, hits fell from 837 to 765 of 1,209.

Both checks inspect the future. Can we **anticipate** the next anchor? The
[prospective rule](plan.md#a-relationship-between-two-speakers) uses the
training majority for the prompt and recent speaker pattern. This located a
group of 2,881 turns with a gain of 518 correct words. The remaining 1,073 lost
one. Applying the direct comparison selectively therefore changed the total from
2,940 to 2,941. Exact six-position matches fell from 314 to 289.

The useful inferred relationship here is a tendency to choose one form of
address when one speaker follows another. The debate record supplies no
guarantee that the previous speaker was the addressee. The evidence cannot
establish friendship, party membership or a dictionary Meaning of either word.

See [training and development decisions](plan.md),
[2021 development output](results/dev.address.txt),
[2022 test output](results/test.address.txt), [the position counts](pairs.py)
and [the writer](address.py).
