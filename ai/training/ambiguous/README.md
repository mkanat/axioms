# Can an opening choose a Meaning?

Change one word of an opening. Keep an ambiguous noun in place. Can two new
sentences develop the intended reading? Consider a particularly successful
example. In each quotation below the first sentence is supplied. Case and
punctuation spacing have been restored throughout.

> After much delay the bill was finally **passed** on Monday. The bill was read
> a first time, and it was carried by a large majority. The house was very
> still, and the proceedings then terminated.

Replace `passed` with `paid` under exactly the same rule.

> After much delay the bill was finally **paid** on Monday. He called for the
> bill, and Disraeli Chancellor of the Exchequer. It is a small sum, and you
> have the money.

The first addition breaks off in the second example. In isolation the **last**
sentence still points toward the right Meaning of bill. For each example, two
readers independently recognized the situation from the last sentence, the word
`bill` and its two possible readings. They could see neither opening.

The apparent success of the first passage is stranger. Four readers accepted it
as a whole, including two skeptical copy editors. Take a look at the four
training paragraphs behind it.

| Collection moved                   | Book    | Origin | Comma position from origin | Independent use between periods |
| ---------------------------------- | ------- | ------ | -------------------------: | ------------------------------- |
| the bill was read a first time     | pg58358 | bill   |                         +6 | pg34439                         |
| it was carried by a large majority | pg25828 | bill   |                        +17 | pg41471                         |
| the house was very still           | pg36744 | passed |                         +8 | pg12161                         |
| the proceedings then terminated    | pg4359  | passed |                        +20 | pg39077                         |

In pg36744, **minutes** passed. Needles click in a quiet house before bedtime.
In pg4359, a vote of thanks passed at a bank meeting. Neither of these two
paragraphs contains `bill`. Even the reader who took `house` to mean a
legislative assembly could not have inferred that reading from the original use
in pg36744.

Across [48 ambiguous nouns](#measuring-a-reading) and
[30 new ones](replication.md), we saw a repeatable effect on the first addition.
Requiring the phrase containing the noun to work as a sentence on its own often
blocked the desired reading. Removing that requirement while using evidence from
the cue helped. The improvement seldom carried through to a coherent second
statement.

## What changed

[Similarity from Symbols](../../symbols.md) warns that aligning rows on one Mass
mixes its Meanings. The [two-sentence construction](../beyond/) already
demonstrated that problem with `bark`. This experiment marks two visible Masses,
the noun and a cue. The text generator sees only one opening with its two marks.
We supply **no gloss or alternate opening** for it to use. The marked positions
are supplied by the experimenter, so this does not test finding the ambiguous
word or choosing the cue unaided.

First take four observed Collections, one from each of four different books.
Align on the frequent Collection `, and` to write `A , and B . C , and D .`.
Require the noun in A alone and **exclude the cue completely**. Ordinarily each
Collection must also have been used between two periods in another book. Carry B
into the ranking of C, and rule out distinctive words from the opening and first
addition in the second. This still leaves many choices. We change which
positions supply the four pieces and how their words are compared. The
[exact rules and commands](methods.md) include source and repetition checks.

Except in Shift, the main rules take all four pieces from positions near the
noun. Each piece can be preferred for a word frequently seen after the noun
(Noun), the cue (Cue), or both individually (Shared). Together especially favors
words recurring after the noun **in paragraphs where the cue is nearby**. This
can prefer a word without copying its use in those paragraphs. Displaced
substitutes a cue from another pair in Shared's comparison. Shift takes the
first addition from Shared, then uses the cue alone for the second, both to find
source positions and to compare the words.

Three authors independently wrote [A–F](af.tsv), [G–P](gp.tsv) and
[Q–Z](qz.tsv), each with 16 different nouns. They supplied two meanings apiece
and two openings differing only in the cue. Both initial readers recovered the
intended reading for all **96 of 96** openings. Neither the writing agents nor
the reading agents provided candidate text for the generator.

## Measuring a reading

Separate blind readers saw each first addition alone (S1), each second addition
alone (S2) or one entire passage. Each addition had its own question about the
same two possible meanings in varying order. In S1, which Meaning does the
actual use of the noun express? In S2, which reading of the absent noun does the
situation favor? The latter question can be answered from a single clue even
when the sentence fails. No reader saw a second version for the same noun. These
are agent judgments, with possible shared biases. The [instructions](reading.md)
and individual judgments are available for inspection.

Right and wrong require both readers to choose the same option. Unclear includes
abstentions and disagreement. Missing outputs are counted separately. **Both**
is stricter. For how many of the original 48 nouns did changing one cue evoke
_both_ readings correctly, each judged independently? A writer that always
produces a convincing passage for the more common Meaning necessarily scores
zero on this measure.

| Rule      | S1 written | Right | Wrong | Unclear | Both / 48 | S2 written | Right | Wrong | Unclear | Both / 48 |
| --------- | ---------: | ----: | ----: | ------: | --------: | ---------: | ----: | ----: | ------: | --------: |
| Noun      |         82 |    27 |    27 |      28 |         0 |         82 |    28 |    31 |      23 |         0 |
| Cue       |         82 |    26 |    20 |      36 |         3 |         82 |    33 |     7 |      42 |         6 |
| Shared    |         82 |    33 |    22 |      27 |         3 |         82 |    29 |    14 |      39 |         3 |
| Together  |         82 |    28 |    22 |      32 |         2 |         82 |    42 |     7 |      33 |         8 |
| Displaced |         82 |    25 |    28 |      29 |         1 |         82 |    17 |    11 |      54 |         0 |
| Shift     |         82 |    33 |    22 |      27 |         3 |         81 |    49 |     1 |      31 |        15 |

- Together gained 17 correct S2 readings and lost four against Shared on the
  same 82 openings. Against Cue it gained 18 and lost nine. For S1, Together
  gained three and lost eight against Shared. The advantages depend on what
  readers are being asked.
- Shared gained 20 correct S2 readings and lost eight against Displaced. Noun
  produced the same S2 for both meanings of 36 of 41 available pairs. Displaced
  changed it in 40 of 41 pairs. Neither recovered both meanings even once. **An
  arbitrary change can make the answer different.**
- Shift gained 29 correct S2 readings and lost nine against Shared among 81
  common outputs. It also recovered both readings for 15 nouns (40 available
  pairs). This stronger result has a simple explanation. The cue alone often
  identifies the situation. No inference from the particular sense used in S1 is
  necessary.

Here are the counts of right readings by independent set of openings. Each cell
gives S1 then S2 successes out of 32 attempts.

| Rule      |     A–F |     G–P |     Q–Z |
| --------- | ------: | ------: | ------: |
| Noun      |   8 / 8 | 11 / 10 |  8 / 10 |
| Cue       |   9 / 6 | 10 / 14 |  7 / 13 |
| Shared    | 10 / 10 | 13 / 12 |  10 / 7 |
| Together  | 11 / 14 | 10 / 16 |  7 / 12 |
| Displaced |   7 / 5 |  10 / 9 |   8 / 3 |
| Shift     | 10 / 13 | 13 / 22 | 10 / 14 |

## A specific use may be a poor candidate to stand alone

Seven nouns failed for **both** settings of the cue. None of the possible
noun-bearing pieces was also observed between periods in another book. At least
60 possible pieces per opening were available without this requirement. This
suggested an exploratory follow-up using the same openings, the same Together
comparisons and fresh readers for newly constructed text.

- **Flexible** accepts a single observed use of A. B, C and D must still have
  separate uses. The first sentence also loses the preference for more separate
  uses, since it uses the smaller of A and B's counts and A's count is now set
  to zero. The second keeps that preference.
- **Anchored** adds one restriction to Flexible. The actual noun in the source
  of A must have the cue within 40 places in the same paragraph. There is no
  fallback.
- **Switch** keeps Together's first addition and all four separate-use tests.
  Change only where to find C and D, using positions near the cue. Compare the
  words using exactly the same Together rule as before. The example with `bill`
  uses Switch.

| Rule     | S1 written | Right | Wrong | Unclear | Both / 48 | S2 written | Right | Wrong | Unclear | Both / 48 |
| -------- | ---------: | ----: | ----: | ------: | --------: | ---------: | ----: | ----: | ------: | --------: |
| Flexible |         96 |    57 |    18 |      21 |        18 |         96 |    47 |     8 |      41 |         9 |
| Anchored |         66 |    42 |     6 |      18 |         7 |         66 |    41 |     3 |      22 |         8 |
| Switch   |         82 |    28 |    22 |      32 |         2 |         81 |    45 |     1 |      35 |        11 |

Flexible gained 28 correct S1 readings and lost four against Together on 82
common openings. On those same openings the counts rose from 11 to 16 of 26, 10
to 18 of 30 and seven to 18 of 26 across the three panels. A changed 81 times
and B changed nine times. In 68 of those 82 cases S2 stayed **identical**,
including 26 of the 28 S1 gains.

Requiring the cue nearby in Anchored gained eight S1 readings and lost 13
against Flexible on the 66 common openings. It left 25 of 48 pairs incomplete.
Switch gained 15 correct S2 readings and lost 12 against Together on 81 common
openings. The much larger difference between Shift and Shared changed both the
source and the ranking.

A simpler shortcut fails to account for most of Together's results. In **72 of
82** outputs neither source paragraph for S2 even contained the cue. Readers
still recognized 34 of those situations correctly, seven incorrectly and left 31
unclear. For Switch, neither S2 source paragraph contained the noun in 76 of 81
outputs. The corresponding counts were 41, one and 34.

A [replication on 30 new nouns](replication.md) raised correct S1 readings from
13 to 22 on 40 common openings, plus 11 more among the 20 previously missing.
The number of correct S2 readings on the shared 40 stayed at 17. Other
comparisons using the cue worked about as well as the joint evidence for S1. The
important combination was allowing the specific use of A and consulting the cue.

## When both sentences hint at the right situation

Consider these two Flexible outputs.

> She prepared a fresh dressing for the wound. Then she applied the antiseptic
> dressing, and a doctor was summoned. Solution of carbolic acid, and he died in
> a few days.

> She prepared a fresh dressing for the salad. Pour mayonnaise dressing over
> all, and serve on lettuce leaves. He was in evening dress, and a pinch of
> salt.

Both readers of each isolated sentence made the right assignment, even for the
last two fragments. Both readers of each full passage rejected S2. The word
`salt` gives the reader a clue, yet the first part of S2 has wandered to another
use of `dress`.

The next table retains **all 96 openings per rule**. “Readable” requires both
additions to pass on their own according to both passage readers. The arrows ask
if the next sentence follows the previous one. “Both right” requires both
independent readings of S1 and both of S2 to agree with the opening. “Whole”
requires a coherent passage developing the opening. “Joint” requires both right
_and_ whole.

| Rule      | Two written | Readable | Opening → S1 | S1 → S2 | Both right | Whole | Joint | Joint after review |
| --------- | ----------: | -------: | -----------: | ------: | ---------: | ----: | ----: | -----------------: |
| Noun      |          82 |       33 |           10 |      13 |         19 |     4 |     2 |                  1 |
| Cue       |          82 |       36 |            7 |       6 |         14 |     1 |     1 |                  1 |
| Shared    |          82 |       36 |           12 |      10 |         20 |     1 |     1 |                  0 |
| Together  |          82 |       31 |           15 |       7 |         22 |     3 |     2 |                  0 |
| Displaced |          82 |       34 |            8 |       5 |          6 |     0 |     0 |                  0 |
| Shift     |          81 |       39 |           11 |       4 |         21 |     1 |     0 |                  0 |
| Flexible  |          96 |       44 |           16 |       9 |         39 |     1 |     1 |                  0 |
| Anchored  |          66 |       31 |           19 |       7 |         32 |     5 |     4 |                  1 |
| Switch    |          81 |       38 |           13 |       8 |         19 |     3 |     2 |                  1 |

Even the first addition shows a difference between identifying a Meaning and
continuing what has been said. Of 57 correct Flexible S1 readings, 37 were also
readable and only 14 continued the opening. Among 18 nouns with both S1 readings
correct, only three passed that continuation check in both directions. Seven
nouns gave the right readings in **both sentences for both openings**. No rule
got a joint success on both openings of even one pair.

We sent all 19 distinct whole-passage passes and 19 other passages to two new
skeptical readers per item. They retained six passes, four of which also met the
joint criterion. No rule scored more than one such success in 96 attempts. The
identity of the passage matters. The Noun success came from `story`, even though
the rule never distinguished both of a noun's meanings correctly.

These tests identify different roles for positional evidence. A widely movable
Collection may apply in many contexts and carry little information specific to
one use. A less common phrase can often preserve a particular sense. Changing
the origin can supply more evidence about the general situation. None of these
steps reliably preserves what was asserted about it.
