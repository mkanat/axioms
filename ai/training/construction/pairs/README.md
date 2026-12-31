# Constructing with two Masses never observed together

Give the constructor `bright` and `considered`, in either order. Both occur in
training, **never in the same row**. Here are three outputs.

| Rule               | Sentence                                                                           | Coherent | Reference relation |
| ------------------ | ---------------------------------------------------------------------------------- | -------- | ------------------ |
| One origin         | middleton had probably considered this in an implausibly bright shaft of sunlight. | Yes      | No                 |
| Direct join        | orange and lemon are considered bright colors.                                     | Yes      | Yes                |
| Two linked changes | i feel that all the apologies should be considered bright side.                    | No       | No                 |

The held-out use has something judged bright. The first output puts `considered`
and `bright` in the right order but relates them to different things. The second
takes a prefix ending at `considered` from Brown training row 4123 and a suffix
beginning at `bright` from row 16046. It discards `important` on one side and
`wore` on the other.

**Order, local relationship and whole-sentence coherence give different
answers.** One count gets the order right on 204 of 278 further unseen pairs. In
the last experiment, both leading rules produced 13 coherent sentences out of
118 requests, and 10 that also kept the reference relationship out of 105 clear
cases. Several used the same generic frame.

```bash
python3 -m ai.training.construction.pairs.generate bright considered
python3 -m ai.training.construction.pairs.generate imagine scarcely
python3 -m ai.training.construction.pairs.unit court orders
python3 -m ai.training.construction.pairs.unit --length clearly reached
```

Run from the repository root after preparing [Brown and Books](../../corpus/).
The constructor uses their 91,584 training rows and the requested words. Runs
show source IDs. The corpus includes dated and sometimes offensive language. The
surveys screen each pair for novelty before construction. Words you supply
yourself may already be neighbors in training.

## Matched test

[Similarity from Symbols](../../../symbols.md) proposes changing origins,
aligning by Mobility and treating Collections as units. The [earlier rules](../)
align on one or two identical words. Every adjacent pair in an output has
already been seen. Those rules can place familiar words at a new distance but
cannot make them new neighbors.

Here we try making exactly one new adjacency, then check how a two-word
Collection can occupy one observed position. The search procedures, rankings,
thresholds and tests are experimental. No labels, dictionaries, grammar rules or
judgments enter construction.

[Selection](panel.py) starts with adjacent lowercase alphabetic words in
held-out sentences. The constructor receives the Masses sorted alphabetically.
The test sentence, actual order and co-occurrence status stay separate. The
held-out use supplies **one possible relation**. Other uses may be quite
reasonable.

- `New` means zero shared training rows. `Known` means one or more, in practice
  1–5. Neither group had a training adjacency in either order. The screen also
  checked ASCII letter runs to catch punctuation and hyphenated compounds.
- Each word has at least four letters, 50–1,200 training occurrences and at
  least ten training documents. Both appear just once in the reference, which
  has 7–30 tokens including punctuation and ends in `.`, `?` or `!`. Previous
  paired prompts are excluded.
- Each block shares one word in the same position across two different reference
  rows from the same corpus. The partners' counts differ by a factor of at most
  1.2. Take the closest matches first with deterministic hash ties. No word or
  reference row recurs across blocks. The 64 blocks have a median partner ratio
  of 1.075. The 50 Brown and 14 Books blocks represent 42 test documents. The
  partners can still differ in usage and sense.

### Making the new adjacency

For each order `x y`, look for `x p` and `q y` where all four Masses differ.
Exclude rows containing the other requested word. For a **direct join**, splice
the prefix through `x` to the suffix from `y`. Compare the immediate signed
Mobility of `x` with `q` and of `y` with `p` using the
[earlier overlap fraction](../). Prefer the larger minimum agreement, then the
larger maximum. The **linked join** requires `q p` itself to occur in a row
containing neither requested word.

With `q p` observed, `x` and `q` share position −1 relative to `p`, and `p` and
`y` share +1 relative to `q`. Can both substitutions hold together? The **two
linked changes** rule replaces `q p` with `x y` in that third row, requiring
observed adjacency to the two retained neighbors. For instance,
`scarcely believe`, `hardly imagine` and `hardly believe` permit the
construction “i could scarcely imagine such good luck was mine.” The first two
came from Books rows 31411 and 949. Brown 41816 supplies the third.

For the joins both whole donors have alphabetic words and the same final mark.
For two linked changes only the third row must be clean in this way. All new
rules keep 5–15 distinct alphabetic words. Every rule rejects an output with
more than 75% of its words in one contiguous training span, ignoring the final
mark. Remaining ties take the largest SHA-256 value of the output.

### Results

The first four numeric columns count out of 64 requests per group, including
abstentions as failures. **Order** compares the two words wherever they appear.
**Complete** and **coherent** describe the whole sentence. **Relation** asks
only about the two words' relationship and broad senses in a clear reference.
**Both** requires coherence and that relation. The last two columns count out of
58 clear uses for new pairs and 50 for known pairs.

| Pair  | Rule                          | Answered | Order | Complete | Coherent | Relation | Both |
| ----- | ----------------------------- | -------: | ----: | -------: | -------: | -------: | ---: |
| New   | One origin (`mass`)           |       64 |    36 |       39 |       11 |        3 |    2 |
| New   | Interval (`inside`)           |       64 |    34 |       35 |        6 |        4 |    2 |
| New   | Direct join (`loose`)         |       64 |    51 |       23 |        5 |       30 |    5 |
| New   | Linked join (`linked`)        |       64 |    46 |       20 |        5 |       20 |    3 |
| New   | Two linked changes (`middle`) |       63 |    52 |       26 |        2 |       34 |    2 |
| Known | One origin                    |       62 |    27 |       45 |       10 |        3 |    2 |
| Known | Interval                      |       62 |    34 |       36 |        5 |        1 |    0 |
| Known | Direct join                   |       62 |    49 |       30 |       10 |       25 |    5 |
| Known | Linked join                   |       62 |    39 |       23 |        9 |       22 |    6 |
| Known | Two linked changes            |       63 |    54 |       31 |        8 |       25 |    6 |

The known pairs gave more coherent results under all three new rules and
slightly fewer under both earlier rules. For the direct join two blocks gave a
coherent result only for the new pair and seven only for the known pair. For one
origin those counts were nine and eight. On the 63 new and 59 known pairs
answered by every rule, the direct join met both criteria on 5 of the 57 clear
new pairs and 4 of the 45 clear known pairs.

Requiring adjacency helps preserve the local relationship on this test, which
deliberately samples adjacent uses. It also leaves plenty of room for broken
English. “when a city has arranged according to all conventional standards.”
preserves the local relation for `arranged` and `according` but is a fragment.

## Inferring direction before construction

For `x y`, count the distinct alphabetic choices `p,q` above. Include all
training rows except those containing both requested words, even rows that could
never supply whole fragments. If the sets of successors of `x` and predecessors
of `y` have sizes $a$ and $b$, with $c$ words common to the two sets, the number
is $ab-c$. The subtraction excludes `p = q`. This measures how many
**different** words can sit on the two inner sides of this ordering. A word
appearing thousands of times in the same position contributes once.

Compare orientations by that count, the count with a witnessed `q p`, or the
proportion with that witness. For `scarcely imagine` versus `imagine scarcely`
the counts are 2,099 and 1,117. The linked counts are 731 and 608. The fractions
prefer the wrong direction.

| Held-out pairs       |   Count | Linked count | Linked fraction |
| -------------------- | ------: | -----------: | --------------: |
| New, matched panel   |   55/64 |        49/64 |           16/64 |
| Known, matched panel |   53/64 |        46/64 |           20/64 |
| Further new, Brown   | 154/208 |      135/208 |          70/208 |
| Further new, Books   |   50/70 |        46/70 |           29/70 |

There were no ties. The further [278 pairs](follow.py) exclude every earlier
requested word and reference row, using each word and row once. The table
suggests a directional asymmetry in the size of observed Mobility sets. The
linked fraction can be large when the denominator is small. These results
concern adjacent uses in a sample of familiar words.

### How much of that result belongs to individual Masses?

As an [additional diagnostic](direction.py), write $R(x)$ and $L(x)$ for the
numbers of distinct alphabetic neighbors to the right and left of $x$, excluding
$x$ itself. When the pair never shared a row, dropping the overlap correction
$c$ above means comparing

$$
R(x)L(y) \quad\text{with}\quad R(y)L(x).
$$

With nonzero counts, this just puts the larger $R/L$ ratio first. **The
correction changed only one of 342 decisions**, breaking a tie. The 278 further
pairs give 203.5 correct for the ratio with half credit for a tie. Putting the
greater $R$ first alone gives 169.5, the greater $L$ last alone gives 166, and
putting the more frequent word first gives 135.5. Counting every occurrence of
each allowed `p,q` combination instead of counting it once gives 161.

Does this ordering persist across a gap? We checked **all** qualifying pair
occurrences from the test files, keeping the reference length, word filters and
absence of any shared training row. This broader check overlaps the earlier
surveys and reuses words and rows. Each pair has an actual separation $d$ in
tokens. First use immediate neighbors as before. Then give the procedure $d$ and
look at alphabetic words exactly $d$ places to either side instead. The last
column also uses $d$ but counts every pair of witness occurrences. Ties give
half credit.

| Separation | Occurrences | Immediate neighbors | Distinct at $d$ | Repeated at $d$ |
| ---------- | ----------: | ------------------: | --------------: | --------------: |
| 1          |         788 |                 594 |             594 |             481 |
| 2          |       1,063 |               464.5 |           615.5 |             557 |
| 3–5        |       3,582 |               1,786 |         1,967.5 |           1,943 |
| 6 or more  |       8,094 |               4,032 |         4,576.5 |         4,612.5 |

The immediate-neighbor rule falls below half at distance two and stays near half
after that. Supplying the separation recovers some direction information. For
distant pairs even counting repeated witnesses does as well overall.
Availability of distant positions can itself reflect where a word sits relative
to Start and End. No separation was supplied for construction.

## Can better evidence for the order improve construction?

We used the 278 additional pairs in three disjoint stages, each responding to
the previous result. These are exploratory tests. The [plan](plan.md) records
each stage before generating its sentences.

### 1. Compare across the join

Keep the direct join proposals. Prefer the order with more choices of `p,q`,
when available. For **matrix** also check the fraction of observed signed
positions of `x` relative to the retained words after `y` and of `y` relative to
those before `x`. For **alignment** instead count the run of identical Masses in
the two donor rows immediately outside the two positions on each side. Include
Start and the terminal mark. Compare the weaker side first, then the stronger,
then the original direct join ranking.

| First 80 pairs, 66 clear | Order | Complete | Coherent | Relation | Both |
| ------------------------ | ----: | -------: | -------: | -------: | ---: |
| Original direct join     |    51 |       29 |        8 |       33 |    5 |
| Prefer direction         |    56 |       29 |        8 |       35 |    4 |
| Then matrix              |    56 |       21 |        9 |       34 |    2 |
| Then alignment           |    56 |       31 |        6 |       38 |    5 |

All four answered every request. Direction alone would order 57 correctly, but
construction also requires an eligible join. Preferring the order changed 31
sentences, gaining two coherent outputs and losing two.

### 2. Move a Collection into one position

What if two Masses can borrow **one** position? Give the proposed Collection
`x y` the leftward neighbors of `x` and rightward neighbors of `y`. Look for a
whole row `A h D` containing neither requested word. Replace the internal Mass
`h` by `x y`. Check the two new outer adjacencies, prefer the direction above,
then try four rankings of exactly these frames.

- **Arbitrary** takes the highest output hash.
- **Immediate overlap** compares the proposed Collection's immediate Mobility
  with that of `h` using the same overlap fraction as before.
- **Signed columns** measures the fraction of signed positions of `x` relative
  to `A` and `y` relative to `D` observed in training. Each position can have
  its own witness.
- **Contiguous runs** measures how much of each side was seen in a single
  stretch outwards from its requested word. The two stretches can come from
  different rows.

The last two include Start and the terminal mark and maximize the weaker
fraction first, then the stronger, then immediate overlap. In Brown row 25683,
replacing `results` yields “the court orders are now being analyzed.” The
contiguous rule chose this. The columns rule chose “the court orders of mrs.”
All five outer positions in that fragment had witnesses, including Start and the
period. The longest observed stretch after `orders` in that direction was just
`of`.

| Next 80 pairs, 71 clear | Answered | Order | Complete | Coherent | Relation | Both | Mean words |
| ----------------------- | -------: | ----: | -------: | -------: | -------: | ---: | ---------: |
| Original direct join    |       79 |    49 |       32 |        6 |       28 |    4 |        9.5 |
| Arbitrary frame         |       80 |    60 |       31 |        1 |       29 |    1 |       10.4 |
| Immediate overlap       |       80 |    60 |       37 |        1 |       32 |    1 |       10.5 |
| Signed columns          |       80 |    60 |       34 |        9 |       41 |    7 |        6.1 |
| Contiguous runs         |       80 |    60 |       27 |        8 |       37 |    7 |        6.1 |

The seven joint successes of each of the last two methods were on **disjoint**
requests. Both rankings selected much shorter outputs. This prompted another
test.

### 3. Control the length and position

On the remaining 118 pairs all methods answered every request and used the same
order, correct 87 times. For each choice take the highest-hash eligible
alternative with that order and length. Then also match the exact position of
the pair and the terminal mark. A control can return the same text.

| Last 118 pairs, 105 clear      | Mean words | Complete | Coherent | Relation | Both |
| ------------------------------ | ---------: | -------: | -------: | -------: | ---: |
| Arbitrary frame                |      10.71 |       45 |        4 |       50 |    3 |
| Signed columns                 |       5.89 |       41 |       13 |       56 |   10 |
| Same length                    |       5.89 |       42 |        5 |       56 |    3 |
| Same length, position and mark |       5.89 |       40 |        7 |       58 |    5 |
| Contiguous runs                |       5.95 |       34 |       13 |       55 |   10 |
| Same length                    |       5.95 |       39 |        9 |       60 |    6 |
| Same length, position and mark |       5.95 |       47 |       12 |       54 |    7 |

Against the most specific control, columns gained nine coherent sentences and
lost three. Runs gained nine and lost eight. For both criteria together, the
gains and losses were 7 and 2 for columns, 7 and 4 for runs. The results suggest
some value in checking signed positions, with few successes and substantial
uncertainty.

A further limitation is repetition. The ten joint successes of columns used only
six distinct frames. Four were “the [ ] was this.” The ten for runs used nine
frames, including “she clearly reached the door.” Even accepted sentences
sometimes say little or depend on an unstated antecedent.

## Judgments and novelty

Each stage used fresh agents. Two readers first judged whether the pair in each
held-out sentence expressed a clear relationship. Use their intersection. For
coherence, other readers saw only unique shuffled sentences with controls mixed
in. Grades are 0 for malformed or incomplete, 1 for complete but awkward,
unclear or incoherent, 2 for complete, natural and coherent. Judges ignored
case, allowed ordinary names and pronouns, and were asked to make no silent
repairs or invented background assumptions. **Complete** requires both at least
1 and **coherent** requires both 2.

Separate readers saw the request, reference and candidate, blind to method. They
could accept the relationship in a locally clear phrase even if the surrounding
sentence failed. Both had to agree that the broad senses and roles matched,
allowing different participants elsewhere. The readers are similar agents and
can share systematic errors. No human ratings were collected. The results leave
open what the constructor can know about the referents of the words.

| Stage           | Clear reference agreement | Coherence grade agreement | Relation agreement | Coherent originals | Coherent permutations |
| --------------- | ------------------------: | ------------------------: | -----------------: | -----------------: | --------------------: |
| Matched pairs   |                   128/128 |                   634/657 |            499/514 |              20/24 |                  1/24 |
| Across the join |                     80/80 |                   259/266 |            175/179 |              20/24 |                  1/24 |
| One position    |                     79/80 |                   425/441 |            333/349 |              21/24 |                  1/24 |
| Length controls |                   117/118 |                   652/677 |            532/556 |              20/24 |                  1/24 |

The controls reuse the same 24 held-out sentences and 24 different held-out
sentences with their words shuffled. The 2,175 outputs contain 1,849 distinct
word sequences. Independent checks verified the absence of training links,
matching and source rows. Every new rule created exactly one unseen adjacency,
the requested pair. Both earlier rules used only seen adjacencies.

A run-length limit still allows near copies. Dropping a final standalone period,
question mark or exclamation point, one text differs by a single word from a
full training row. The alignment rule changed `even` to `quite` in Books 18472
and both sets of judges accepted the result. Dropping all trailing punctuation
tokens, including a closing quote, finds one more text, “who can require
imagination it?” It failed coherence.

## Reproduce

After [corpus preparation](../../corpus/), run in order from the repository
root. Selection writes the order-free inputs separately from the reference keys.
The constructors read only those inputs and the training rows. Generated
material stays under `tmp/symbols/construction/pairs/`. The scorer checks the
digests of the files that identify each judgment. The small tracked TSVs hold
blind ID and two grades. The output keys include the request, method, text,
length, longest training span, tie flag, displaced Masses or origin, and source
IDs. Ties are over distinct texts before the hash choice. The scores apply to
just one such choice.

```bash
python3 -m unittest ai.training.construction.test_construction
python3 -m ai.training.construction.pairs.panel
python3 -m ai.training.construction.pairs.generate
python3 -m ai.training.construction.pairs.blind
python3 -m ai.training.construction.pairs.score
python3 -m ai.training.construction.pairs.follow
python3 -m ai.training.construction.pairs.crossing
python3 -m ai.training.construction.pairs.blind --follow
python3 -m ai.training.construction.pairs.score --follow
python3 -m ai.training.construction.pairs.unit
python3 -m ai.training.construction.pairs.blind --unit
python3 -m ai.training.construction.pairs.score --unit
python3 -m ai.training.construction.pairs.unit --length
python3 -m ai.training.construction.pairs.blind --length
python3 -m ai.training.construction.pairs.score --length
python3 -m ai.training.construction.pairs.check
python3 -m ai.training.construction.pairs.direction
```
