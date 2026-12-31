# Change one Mass and choose between the same names

Give the program two observed headings, `pro fm` and `sama tv`, for either
continuation. The middle word is the only change in the prompt.

| Prompt              | Other headings found after it | Words inferred from those headings          | Match in `pro fm` | Match in `sama tv`   |
| ------------------- | ----------------------------: | ------------------------------------------- | ----------------- | -------------------- |
| `sister station of` |                            22 | licensed, am, radio, serve, refer           | radio             | —                    |
| `sister channel of` |                            18 | owned, television, network, launched, refer | —                 | television, launched |

These are held-out article rows 29,232 and 46,253 on
[Structured](../../corpus/README.md). Neither name had appeared in training
after either three-word prompt. The two choices agree with the held-out
positions. In a different pair, comparing `of radio station` and
`of sister station` with `wpeg` and `wpbg`, both choices were reversed. Both
headings concerned radio. Their introductory words offered a poor way to tell
which station the writer meant.

This **two-choice test supplies both possible names**. The
[earlier work on factual continuations](../descriptions/README.md) had to find
its own names. That work learned one useful association from just nine headings.
Here we ask how often other descriptions can distinguish two positions, using
each three-word prompt only once.

## A different comparison for every placement

[Similarity from Symbols](../../../symbols.md) proposes using similar Mobility
as evidence for investigating Meaning and then using Meaning to find positions.
Our experiment uses one position after a Collection, and a second set of
positions near the beginning of a text describing the first occupant.

1. In each held-out article find a short training title after a three-word
   phrase. The phrase has three known alphabetic words, each usually lowercase
   or tied away from Start. The middle word occurs at most once per thousand
   training positions. Require at least 12 training occurrences of the phrase.
2. Take one to four alphanumeric words for the name, preferring the longest
   qualifying title. Both endpoints must be capitalized and usually capitalized
   in training. Reject a following capital to reduce short starts of longer
   names. Drop the example if the whole phrase and name together occur in
   training.
3. Pair examples matching on their first and third words and answer lengths.
   Require different middle words and no shared answer words. The frequencies of
   the last Masses of the names must be within a factor of four. Exclude any
   pair where either name was observed after the _other_ prompt in training. Try
   smaller groups first, then earlier positions. Prefer closer relative
   frequencies. Never reuse an article, name or three-word prompt.
4. Give each prompt both names in alphabetical order. Find titles occupying the
   very next position after the same three Masses in training, sampling up to
   8,192 positions. Omit **all titles eligible in step 2**, even those never
   paired, as occupants and as headings of articles supplying observations.
   There were 31,562 potential placements in Structured test articles, excluding
   20,357 titles from these uses.
5. Read the first 20 positions of the other titles' introductions. Use the
   [same eligibility and ordering](../descriptions/align.py) as in the factual
   study, requiring at least 12 distinct titles. Take the top ten words by
   squared number of supporting titles divided by all occurrences. Then remove
   spelling matches to the prompt and either possible name, using the
   [earlier spelling rule](../README.md). No replacement.
6. Count exact occurrences of these inferred words in the first 20 positions of
   each offered heading's introduction. Each distinct word contributes once. A
   strict win requires more matches. A tie leaves the placement undecided. The
   rule does not force different answers.

The test articles supply placements. The offered names' own introductions remain
available in training. The example builder sees the observed names to match
conditions and check exclusions. The inventory of excluded titles therefore
depends on the test articles, including unpaired examples. The comparison gets
this inventory, the phrase and alphabetized alternatives. The assignment of the
names to the two phrases is kept in a separate key. A name can coincide with a
disambiguation heading, a shorter fragment of the actual referent, or another
sense entirely.

## What happened on test articles?

On development we compared caps of one, five or many uses per phrase, one, three
and ten words, exact and similar spellings, with and without spelling
exclusions, and several controls. The final rule got both placements right in
188 of 3,076 development pairs. The [plan](plan.md) preceded application to the
separate test articles. The primary comparison is both correct versus rotating
the lists of inferred words halfway among those of exactly the same length.

**184 of 3,137 pairs were strictly correct on both placements**, compared with
10 under rotation. The 2026 test has 6,274 individual placements. Of those,
4,156 received at least one inferred word. Both prompts did in 1,490 pairs. Most
individual placements tied.

| 2026 procedure                                     |     Right |   Wrong |      Tied | Both right | Both wrong |
| -------------------------------------------------- | --------: | ------: | --------: | ---------: | ---------: |
| **Inferred words**                                 | **1,596** | **665** | **4,013** |    **184** |     **13** |
| Rotated lists                                      |       743 |     729 |     4,802 |         10 |         15 |
| First remaining word                               |       699 |     377 |     5,198 |         32 |          2 |
| Visible middle word or similar spelling            |       283 |      44 |     5,947 |         23 |          0 |
| Add this spelling vote to inferred words           |     1,733 |     666 |     3,875 |        237 |          9 |
| Order words by number of titles alone              |     1,616 |     711 |     3,947 |        174 |         17 |
| Infer from titles just before the phrase           |       333 |     232 |     5,709 |          8 |          2 |
| Check positions 20–39 in the offered introductions |       669 |     293 |     5,312 |         29 |          2 |
| Drop words appearing on at least 1% of lists       |       601 |      99 |     5,574 |         48 |          1 |

- **Repetition matters.** There were 2,212 inferred spellings. The word `refer`
  appeared on 3,661 lists. Removing widespread words left fewer decisions and a
  higher share of right ones among those made.
- **Coverage differs by direction.** In 322 pairs each prompt had words from
  both directions. Limit each prompt to the smaller of its two list lengths.
  Learning from following headings gave 21 fully right and four reversed pairs.
  Learning from preceding ones gave eight right and two reversed.
- **Position near Start matters.** Restrict to 1,716 pairs where both offered
  headings have at least 40 positions. Positions 0–19 yielded 104 fully right
  and eight reversed. Positions 20–39 yielded 23 right and two reversed.
- **Other development examples can repeat.** On 526 pairs where neither name nor
  either triple occurred among even the potential development examples, the
  method gave 20 fully right and two reversed. Rotation gave zero right and one
  reversed.
- **The earlier snapshot gives a similar comparison.** In 1,486 pairs from 2023
  there were 73 fully right and five reversed, compared with three right and
  three reversed on rotation. Of 2,972 decisions, 658 were right, 319 wrong and
  1,995 tied. The two tests share 1,168 observed phrase-name placements and 151
  complete pairs. On the 630 earlier pairs sharing neither placement, both
  preferences were right in 27 pairs versus one under rotation.

An additional [audit](audit.py) rechecked the text and four exclusions per pair
in the training index, term filtering, frequency matching and the vote totals.
The comparisons show that the descriptive spellings associated with a position
can help choose among names. Even adding the visible spelling evidence leaves
3,875 ties. The two possible names can fit for different reasons, and a
continuation different from the writer's can be entirely sensible.

## Reproduce

Use the [same setup](../README.md#reproduce) for indexes and interior case
counts. Only small checksums and code are kept here. All raw placement lists and
keys stay under `tmp/symbols/phrasing/contrasts/`.

```sh
python3 -m unittest ai.training.phrasing.contrasts.test_run
for source in structured encyclopedia
do
  for split in dev test
  do
    python3 -m ai.training.phrasing.contrasts.run --source "$source" --split "$split"
    python3 -m ai.training.phrasing.contrasts.score --source "$source" --split "$split"
  done
  python3 -m ai.training.phrasing.contrasts.audit --source "$source"
done
python3 -m ai.training.phrasing.contrasts.audit --overlap
sha256sum -c ai/training/phrasing/contrasts/protocol.sha256
```
