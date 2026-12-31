# Can the second piece tell us where the first ends?

Consider an invented input, `thelanternisviolet.`. The program has never seen
`thelantern` trade places with anything. One way to find its end is to ask which
piece can move **past** it. Here is what the program writes.

| Rule                                                               | Cut it uses            | Result                |
| ------------------------------------------------------------------ | ---------------------- | --------------------- |
| Require both pieces to have moved in those positions               | —                      | Abstains              |
| Find the earliest familiar second piece, ignoring direction        | `t he lanternisviolet` | `hetlanternisviolet?` |
| Require that second piece to have moved to the front of a question | `thelantern is violet` | `isthelanternviolet?` |

Try moving back. Now `he` **does** have the expected role. The same rule divides
`ist he lanternviolet` and writes `heistlanternviolet.`. A position that helps
discover one boundary can also break a different word apart.

## What the writer learned

Following [Similarity from Symbols](../../../symbols.md), use the Mass of
letters to align whole Collections. Find two bodies related by `A H T .` ↔
`H A T ?`. Take A as the origin. H occupies position +1 in the first row and −1
in the second, measured in Collections. Taking H as origin reverses both signs.
Keep the start fixed and the final mark to distinguish the two orders. The
spaces here are hypotheses. [Search](../motions.py) uses only lowercase ASCII
letters and the final mark. Pieces can span several words.

Of 1,635,630 Tatoeba training rows, [the earlier search](../methods.md) found
2,340 pairs with just one possible exchange. These involve **4,657 distinct
bodies** and 429 distinct (A, H) combinations. Keep each A that exchanged with
at least two different H, then the H that exchanged with any such A. This gives
42 openings and 38 movers. No spelling belongs to both inventories here. These
are observed positions, evidence about possible Mobility. One can feed those
positions back into the search for Masses.

The [plan](plan.md) distinguishes finding the cuts when both strings are
available from **writing** the other string from an unspaced input alone. The
latter requires choosing a partner as well as the cuts. The rules and search
limits are experimental choices. This follow-up is exploratory. We had seen the
ambiguous training results and the earlier writing studies.

## Withhold the entire first spelling

Take each of the 248 distinct first spellings in statements in turn. Remove
every observation containing that spelling as either A or H, plus any sharing a
complete body with the held pairs. Rebuild the inventories. Repeat for the 42
first spellings in questions. Each writer receives just the source letters and
final mark. It tries all first pieces within the bounds, looking for the
earliest allowed second piece, longest at that start. No true cut or length is
supplied.

Each direction has 2,340 paired requests, counting abstentions as misses. The
percentages in parentheses give **each withheld spelling equal weight**. The
length check and the stricter exclusion below were added
[after seeing the results](checks.md).

| Which second spellings can move?                        |  Write a question | Write a statement |
| ------------------------------------------------------- | ----------------: | ----------------: |
| Either inventory                                        |     1,648 (26.8%) |     1,723 (66.1%) |
| Either, restricted to lengths seen in the expected role |     1,735 (41.7%) |     1,723 (66.1%) |
| Opposite role                                           |          0 (0.0%) |          8 (2.4%) |
| **Expected role**                                       | **2,161 (78.8%)** |     1,737 (65.1%) |

- The expected second piece remained available 2,259 and 1,975 times. The writer
  attempted 2,284 and 2,291 changes respectively. It sometimes found another
  piece when the desired one was missing.
- When asking, requiring the expected role gained 513 and lost none relative to
  pooling. The gains covered 129 first spellings. **Every gain prevented an
  earlier cut.** Just three interfering spellings accounted for 495 of them,
  `he` (269), `mary` (133) and `i` (93). All 133 involving `mary` occurred under
  one withheld first spelling. In reverse, 22 gains and eight losses give little
  advantage. The equal-spelling comparison reverses.
  [Counts of competing spellings](intrusions.tsv)
- Remove every training pair containing the first spelling **anywhere** in
  either body, even across boundaries. Asking still gets 2,155 against 1,642
  pooled and 1,729 using lengths. Telling gets 1,732 against 1,718 for both
  controls. [Additional checks](checks.tsv)

These are favorable conditions. An actual exchange exists for every input, and
the set of training observations changes with the withheld group. Frequent names
and sentence forms recur. [Both rows came from CK](../README.md) for 1,112 of
the 2,340 pairs. Exact letters do not establish the intended Meaning. Even one
of the unique training pairs [breaks a word apart](../README.md).

## Give the writer ordinary requests

Reuse all [480 Tatoeba test prompts](../../questions/plan.md) and
[320 Brown and Books prompts](../../questions/transfer-plan.md). The samples
require 3–20 words and overrepresent questions. For each prompt two earlier AI
readers worked separately with spaces, using the same underlying model. They
agreed on 593 rewrites and 203 declines and disagreed four times. Compare the
exact letters and terminal of every agreed rewrite. A different valid answer can
miss. Each writer here has the original full training inventories.

Of **414** agreed questions, **170** are reachable by any permitted rotation. Of
**179** agreed statements, **108** are reachable. These ceilings come from
checking all possible outputs against the references after prediction. The
writer cannot add, drop or change letters.

| Rule                           | Questions exact of 414 | Offered of 414 | Offered on 26 declines | Statements exact of 179 | Offered of 179 | Offered on 177 declines |
| ------------------------------ | ---------------------: | -------------: | ---------------------: | ----------------------: | -------------: | ----------------------: |
| Observed pair                  |                     76 |             87 |                      0 |                      74 |            136 |                       4 |
| Both expected roles            |                     98 |            107 |                      0 |                      84 |            151 |                       1 |
| Second piece, pooled           |                     80 |            402 |                     24 |                      79 |            175 |                     168 |
| Second piece, expected lengths |                     92 |            373 |                     19 |                      79 |            175 |                     168 |
| Second piece, expected role    |                    139 |            271 |                      5 |                      79 |            174 |                     154 |

The second-piece rule got **139 of 414** agreed questions, including 76 of 228
on Tatoeba, 23 of 87 on Brown and 40 of 99 on Books. Relative to pooling, 59
changes gained an exact match and none lost one. On 36 of those 59, `he` had
interfered. Of the questions the rule offered on agreed requests, 132 missed the
reference. Requiring both roles produced just nine such misses. In reverse the
second-piece rule got 58 of 126 on Tatoeba, 7 of 31 on Brown and 14 of 22 on
Books. It attempted **154 of 177** changes both readers declined. Knowing one
piece often gave too little information to decide whether a change made sense.

## Require both pieces and test the return trip

The [two-piece writers](model.py) prefer the longest exchanged prefix, then the
higher count for the pair, then the alphabetically first output.

1. Withhold each **combination** (A, H) in turn along with both complete bodies
   of all its witnesses. Rebuild the inventories after every exclusion. Both
   roles survive for 1,905 of the 2,340 pairs. The writer recovered 1,881
   questions and 1,875 statements. Giving each of the 429 combinations equal
   weight reduces these rates from 80.4% and 80.1% to **38.7% and 38.0%**.
   Pooling the inventories got 1,881 and 1,860. Requiring the exact observed
   pair cannot succeed by construction.
2. Require the proposed output to return to the input on a second application.
   This left **1,856** successes each way. All 25 and 19 proposals discarded by
   this check had been correct. A reversible mistake can survive.
3. Find natural pairs separately within Tatoeba development and test. Neither
   body of any pair occurred among the 4,657 training bodies used. In each
   direction the role writer recovered 51 of 60 development partners and 25 of
   36 test partners. The observed-pair writer did better at 54 and 27. These
   small samples again select for answers reachable by construction.

## When both strings are already known

The earlier search left 134 ambiguous training pairs unused. Their 268 bodies
are disjoint from the 4,657 used. Each had one cut matching the projected word
edges **on both sides**. Requiring both roles resolved 133 correctly and
abstained once. Pooling both inventories did just as well. Picking the shortest
unchanged tail got 125. Only seven correct answers used an observed pair.

**124 of 134** exchange `this` and `is`. On the other ten, the two inventories
resolve nine whether pooled or directed. Shortest tail gets one, longest tail
gets eight and leaves one tie. The only ambiguous development and test pairs,
one each, both exchange `this` and `is`. They say little about other forms.
[Pair counts](pairs.tsv) · [Cut choices and ties](cuts.tsv)

## Replay

Use Python 3.12 or later at the repository root. Prepare the
[Tatoeba, Brown and Books sources](../methods.md) and run through
`ai.training.movement_letters.motions` in those instructions. Only the projected
letters and space references from the word division step are needed. The earlier
panel digests are in the repository.

```sh
m=ai.training.movement_letters.rotations
d=ai/training/movement_letters/rotations
out=tmp/symbols/movement_letters/rotations
python3 -m unittest "$m.test_rotations"
python3 -m "$m.model" 'thelanternisviolet.' 'isthelanternviolet?'
python3 -m "$m.study" "$out" --predict-only
cmp "$d/decisions.sha256" "$out/decisions.sha256"
python3 -m "$m.study" "$out"
for f in decisions.sha256 pairs.tsv cuts.tsv writing.tsv
do
  cmp "$d/$f" "$out/$f"
done
python3 -m "$m.checks" "$out/checks"
cmp "$d/checks.sha256" "$out/checks/decisions.sha256"
cmp "$d/checks.tsv" "$out/checks/writing.tsv"
cmp "$d/intrusions.tsv" "$out/checks/intrusions.tsv"
```

[Full writing counts](writing.tsv) use the **input** mark. `n` includes declines
and disagreements, `offered` counts all proposals, and `agreed` counts usable
targets, including all known partners in the paired tests. `macro` averages
accuracy within withheld groups equally. `supported` counts targets retaining
both expected roles in the combination test, or the second in the first-spelling
test. Gains and losses compare exact matches on the same inputs with the named
baseline. The digest files in this directory identify the ordered decisions
before consulting spaces and panel answers. Replaying the decisions and
additional checks on Python 3.13 reproduced the Python 3.14 digests and
additional tables with a different hash seed.
