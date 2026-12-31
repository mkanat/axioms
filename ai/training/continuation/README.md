# Completing a prefix and finding End

With **nothing to the right visible**, a predicted End can guarantee that a
sentence finishes. Requiring the last two Masses and End to agree in one row
greatly reduced repetition. Under that rule even a perfect chooser could
reconstruct only **6 of 9,133 new endings** containing an alphabetic token on
the prefixes it could answer. Including abstentions gives **6 of 9,411**.

This applies [alignment by Mass](../../symbols.md#alignment-by-mass),
[Collections](../../symbols.md#alignment-of-collections) and
[position sets](../../symbols.md#4-combining-the-matrices). The selection rules
and recursive walk are experiments.

## Try it

Prepare the [shared corpus](../corpus/) first, then run from the repository
root.

```sh
python3 -m ai.training.continuation.run --prefix 'The horse jumped over the'
python3 -m ai.training.continuation.run --corpus brown --split test
python3 -m ai.training.continuation.run --corpus books --split test
python3 -m ai.training.continuation.prompts
python3 -m ai.training.continuation.test_matrix
```

Separate punctuation with spaces. All comparisons use casefolded Masses. The
prompt audit recreates the anonymous proposals, verifies their digests and
reports the archived readings.

## Predicting the next Mass

Each occurrence of the last visible Mass defines a training row aligned at zero.
Every row supplies a +1 entry, possibly End. Repeated occurrences in a sentence
are separate witnesses.

- **Last** takes the most frequent entry over all rows.
- **Best** takes the most frequent entry in the rows matching the most earlier
  visible Masses at their signed offsets. Those matches can be nonadjacent.
- **Repeated** starts there and admits successively lower agreement counts until
  some +1 entry occurs twice. If none does, use all rows. Count over the union.
- **Nearest** applies the same repetition rule with just the preceding Mass as
  an extra origin.
- **Displaced** reverses the first three of the five visible Masses, keeps the
  nearest two unchanged and runs Repeated.

The experiment uses the first five tokens of every test sentence at least that
long, even when the fifth token ends the sentence. The predictor sees neither
the length nor any later token. An unseen final Mass causes abstention. All such
misses count. Each of k tied winners gets 1/k credit. To write actual
continuations we take the lexicographically first winner, with End sorting
first.

These are fractional counts of correct predictions. The alphabetic columns
restrict scoring to alphabetic targets after predicting over all symbols.

| Rule      | Brown / 5,480 | Alphabetic / 4,607 | Books / 5,080 | Alphabetic / 3,981 |
| --------- | ------------: | -----------------: | ------------: | -----------------: |
| Last      |        831.56 |             581.33 |        865.24 |             468.69 |
| Best      |        779.91 |             506.69 |        824.06 |             472.91 |
| Repeated  |        946.96 |             647.57 |        960.55 |             565.25 |
| Nearest   |        923.22 |             647.00 |        973.24 |             566.52 |
| Displaced |        913.39 |             633.17 |        961.66 |             571.64 |

The strongest matching row can be accidental. On Brown, Repeated improved on
Last in 41 of 52 documents, lost in 9 and tied in 2. But it added just 0.57
alphabetic hits over Nearest. On Books even displacing the three farther origins
barely mattered. Most of the useful evidence here was local.

Brown had 203 abstentions and 192 unseen next Masses. Books had 117 and 104
respectively. These can overlap. Repeated tied on 873 Brown and 700 Books
prefixes. We explored the rules on 5,605 Brown development prefixes before
testing. Best scored 754.57 hits there and Repeated scored 924.04.

## An End can guarantee termination

Let d be the remaining surface token count, including punctuation. End sits one
position beyond the last surface token. Suppose the current Mass x has been
observed at offset −(d + 1) from End. While d > 0, choose a Mass y satisfying

$$
+1 \in M(y,x), \qquad -d \in M(y,\mathrm{End}).
$$

There must be a choice. A row witnessing x at that distance has a successor in
the required column. Every admitted y occupies the right column in at least one
row, so repeat the argument with d − 1. At zero there is a direct step to End.
This works even when different rows witness the two cells.

To get d, first choose the next Mass by Repeated. Take the distances observed
where it immediately follows the last visible Mass. Keep distances supported by
the most visible origins. A Mass i places before the last one supports d if it
has ever had d + i surface tokens after it. Take the lower median over retained
occurrences, so the chosen d has an actual witness. Choosing End itself gives
d = 0.

On the **5,277 answered Brown** and **4,963 answered Books** prefixes, this
predicted the exact remaining length 340 and 310 times. It underestimated length
on average, predicting 9.65 and 11.65 tokens versus 16.90 and 20.56 observed.
The mean absolute errors of 10.60 and 14.79 tokens exceeded even those of the
training median for all rows of at least five tokens, 9.39 and 14.62.

Deciding to stop immediately was easier. Among answered Brown prefixes, Repeated
chose End 111 times, catching 103 of the 112 actual stops. For Books it chose
End 217 times, catching 157 of 173. The visible prefix can already include
punctuation.

## Changing the origin after every step

**Free** repeats Last after the first prediction until End or a cycle. Returning
to a Mass proves a cycle because its selected successor is fixed. This happened
on 4,415 Brown and 4,203 Books prefixes. The following four rules share that
first prediction and the inferred d.

- **Separate** uses the two matrix cells above, taking the most frequent +1
  entry permitted by End.
- **Shared** counts only occurrences where one row witnesses both cells.
- **Pair** also requires the preceding Mass in that row at the preceding
  position. The initial witness for d supplies a starting pair. Each step gives
  a witness for the next pair, so termination still holds.
- **Replay** takes the entire ending from the compatible row with the most
  aligned prefix positions, breaking ties by training order.

There is a reason to let go of old origins. Hold a pool of rows aligned on End.
If we retain every old agreement and always take the next Mass from a maximally
matching row, we force replay. That row gains one match. No other row can gain
more. The set of winners can only shrink. Pair drops earlier constraints,
letting new rows in.

Here **new** means no training sentence ends in the proposed token sequence.
**Repeat** means that the ending contains an ordered adjacent pair at least
twice. Counts use all answered prefixes.

| Rule     | Brown new | Brown repeat | Books new | Books repeat |
| -------- | --------: | -----------: | --------: | -----------: |
| Original |     4,837 |          504 |     4,314 |          898 |
| Separate |     4,619 |        3,462 |     4,456 |        2,989 |
| Shared   |     4,321 |        1,401 |     4,282 |        2,001 |
| Pair     |     3,526 |          159 |     4,014 |          823 |
| Replay   |         0 |          136 |         0 |          281 |

Pair recovered 0 of 4,968 Brown and 3 of 4,540 Books endings containing an
alphabetic token. At individual alphabetic positions after the first prediction,
Pair matched only 411 of 69,729 and 366 of 79,742. Every exact recovery of a
text-bearing ending in this corpus test reused an observed ending.

### Could a better choice have recovered a new ending?

We checked the original endings **after generation**, ignoring all votes and tie
breakers. Each row of this table adds one requirement to the ones above. It
counts entire endings that still have a possible path.

| Cumulative requirements                                             | Brown | Books |
| ------------------------------------------------------------------- | ----: | ----: |
| New ending containing an alphabetic token                           | 5,010 | 4,401 |
| Last visible Mass observed (answered prefixes)                      | 4,823 | 4,310 |
| All its Masses observed                                             | 2,884 | 2,954 |
| All adjacent steps observed, from the last visible Mass through End |   182 |   509 |
| Every Mass on this path observed at the required offset from End    |   155 |   447 |
| First step and distance together in one row (Separate)              |   106 |   313 |
| Each step and its remaining distance together (Shared)              |    21 |    95 |
| Also the preceding Mass in each step's row (Pair)                   |     0 |     6 |

The [evaluator](run.py) skips unanswerable prefixes before testing paths. The
first row restores the 187 Brown and 91 Books cases where the fifth Mass was
unseen. Recount both rows directly from the splits with the same definition of a
[new ending](matrix.py).

```sh
python3 - <<'PY'
from pathlib import Path
from ai.training.continuation.matrix import Matrix
from ai.training.continuation.run import _read

for name in ("brown", "books"):
    path = Path("tmp/symbols") / name
    m = Matrix(_read(path / "train.txt"))
    rows = [r for r in _read(path / "test.txt")
            if len(r) >= 5 and any(w.isalpha() for w in r[5:])
            and not m.seen_ending(r[5:])]
    print(name, len(rows), sum(r[4] in m.positions for r in rows))
    del m
PY
```

The biggest loss after vocabulary came from requiring exact neighbors. Even the
first step to a hidden Mass can fail if the visible and hidden Masses have never
occurred together in that order at +1. Tightening the witnesses to avoid
repetition then eliminated nearly all remaining paths. In fact Pair can never
invent an ending of three tokens or fewer. Its last step witnesses the final
token and up to two previous generated tokens together at End in one row. Longer
endings can combine several such observations.

## Can Mobility choose a sensible ending?

**Brief** finds the longest consecutive Collection ending at the visible
boundary with at least two witnesses, falling back to the last Mass alone. Among
those rows predict the most frequent Mass at −1 from End, then take the shortest
observed distance to End with that final Mass. Retrieve the most common entire
ending from those witnesses.

**Mobile** keeps Brief's choice of final Mass and shortest distance to End.
Among those witnesses compare the Mass just before the aligned Collection with
the Mass at the corresponding position in the prefix. For each Mass take its set
of observed (signed offset, neighbor) cells at −1 and +1, including Start and
End. Rank agreement by the size of the intersection divided by the size of the
union. Keep the strongest witnesses and compare the next earlier position,
repeating to the beginning. Missing positions give zero agreement. Take the most
common entire ending among the remaining witnesses, breaking ties
lexicographically.

Brown training contains no `jumped over`. Of 287 occurrences of `over the`, 271
come in rows ending in a period. The shortest such endings have two tokens.
Among 33 witnesses, Brief chooses `world .` with three votes. Mobile compares
`jumped` to the Mass before `over the`. The best match is `break` with 14 shared
cells out of 87 in the union, just ahead of `hung` at 12 of 77. That gives **the
horse jumped over the seats .** The original `break over the seats` describes a
wave. Shared Mobility suggested a usable position without establishing a shared
Meaning.

### Two blind readings

Two separate model agents independently read each panel without method names.
Identical texts got one ID. The readers gave 0 to broken sentences or fragments,
1 to formed but implausible sentences and 2 to sensible ones, allowing for
capitalization, token spacing, quotation marks and older usage. Both used the
same underlying model. These are small qualitative checks with no independent
human validation. Ratings never enter the symbol tables.

All entries below are counts out of 40. **Formed** requires both readers to give
at least 1. **Sensible** requires both to give 2. **Adds text** counts sensible
completions adding an alphanumeric character. **Unseen text** further requires
that after removing trailing punctuation, the addition occur nowhere as a
contiguous training span.

| [Supplied prompts](prompts.txt) | Formed | Sensible | Adds text | Unseen text |
| ------------------------------- | -----: | -------: | --------: | ----------: |
| Separate                        |      3 |        1 |         0 |           0 |
| Shared                          |     14 |        4 |         3 |           3 |
| Pair                            |     20 |        9 |         8 |           4 |
| Replay                          |     22 |       15 |        14 |           0 |
| Brief                           |     22 |       20 |        15 |           0 |
| Mobile                          |     22 |       19 |        14 |           0 |

The readers [agreed on 179 of 184 texts](ratings.tsv). Brief and Mobile supplied
only punctuation or nothing on 15 prompts, versus four for each other method.
Realigning by Mobility changed seven answers. For `she looked out of the`, it
changed `apartment .` to `war .`. Pair sometimes made a sensible new ending, as
in `the boy wanted to know` followed by `what i'm going to do with the ladies .`
But two of the four successes attached `other end of the world .` to both rain
falling and a cat sleeping.

### Does fixing Start prevent fragments?

After seeing fragments in the first panel we tried a separate comparison. Take
distinct five-token Brown test prefixes with all five tokens alphabetic. Require
the prefix to be absent everywhere in training and the final Mass to have been
seen in position five. Take the first 40 in SHA-256 order of the space-joined
casefolded prefix. Only the visible text and training observations determine
selection.

**Anywhere** uses Best's matching rows, then Brief's final Mass and shortest
distance rule. **Start** does the same with rows aligned on both Start and the
last visible Mass. **Start + Pair** keeps Start's first prediction and distance,
then runs Pair. The original continuation was included anonymously.

| Held-out prefixes | Formed | Sensible | Adds text | Unseen text |
| ----------------- | -----: | -------: | --------: | ----------: |
| Anywhere          |     28 |       19 |        17 |           0 |
| Start             |     21 |       18 |        18 |           0 |
| Start + Pair      |     19 |       11 |        11 |           0 |
| Original          |     38 |       37 |        37 |          37 |

The readers [agreed on 128 of 132 texts](start_ratings.tsv). For
`a steering committee of students`, fixing Start changed the fragment
`and of teachers .` to `received laboratory training .`. For
`suddenly he saw something which` it changed `has not previously existed .` to
`way the ball was bouncing .` Fixing Start removed all five punctuation-only
answers from Anywhere, but reduced the number of well-formed answers overall.
Start + Pair generated 16 new endings. All 11 answers that both readers judged
sensible reused observed endings.
