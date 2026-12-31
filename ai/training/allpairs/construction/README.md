# One change can lead to several more

Give the writer
[CK's training row](https://tatoeba.org/en/sentences/show/4014291) and replace
the first word, `Tom`, with `They`. How much of the rest of
[CH's held-out row](https://tatoeba.org/en/sentences/show/7407834) can it
recover?

| Origin                                     | Evidence   | Decision     |
| ------------------------------------------ | ---------- | ------------ |
| Tom → They                                 | 2 of 2     | makes → make |
| Tom → They                                 | 604 of 623 | his → their  |
| Tom → They, paired with his → their        | 2 of 2     | bed → beds   |
| Tom → They, pooling over the second change | 2 of 4     | no majority  |

Only the joint rule among those last two recovers **make their own beds every
morning**, absent as a unit from training. The two extra observations in the
pooled count kept `bed` when changing `he` or `himself`. We selected this
example after scoring. English from Tatoeba, case folded and adapted under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

## What was possible and what was chosen?

The examiner uses the answer to **supply a close training row**. The writer sees
its words and the replacement first word. It receives no locations, edit count
or remaining target words. This tests reconstruction given a strong hint.
Different answers can fit the same request.

Each cell gives the number of exact targets in the proposal set, then the number
selected as first choice. Edits exclude the given substitution.

| Evidence or control                             | Two edits, 20,120 trials | Three edits, 35,492 trials |
| ----------------------------------------------- | -----------------------: | -------------------------: |
| At most one additional substitution             |                    0 / 0 |                      0 / 0 |
| Original change alone                           |                807 / 748 |                    57 / 55 |
| All prior changes, latest first                 |                899 / 683 |                    97 / 64 |
| Same proposals, earliest first                  |                899 / 774 |                    97 / 76 |
| Match sites and counts, use common replacements |                890 / 688 |                    89 / 54 |
| Veto conflicting changes                        |                716 / 661 |                    47 / 45 |
| Add three-slot evidence, pooled                 |            1,193 / 1,041 |                   125 / 87 |
| Add three-slot evidence, joint                  |            1,201 / 1,055 |                  134 / 101 |

- **Reusing a change opened paths.** Across both columns the recursive rule
  added 2,566 distinct drafts summed over trials, including 132 exact answers.
  Against its matched control it gained 21 reachable answers and lost four.
  Latest-first selection won 124 and lost 180 against the original change. None
  of the 97 reachable three-edit answers required three successive dependencies.
  Each could be built with depth at most two.
- **Most of the improvement came with the extra observations.** Joint won 406
  first choices and lost 53 against the original change. Against pooled it won
  86 and lost 58. Joint proposed 100,125 drafts against 99,480 pooled, gaining
  37 reachable answers and losing 20. Keep the joint choice's exact edit sites
  and replace only its joint edits by the most common actual change in the
  pooled votes. Joint won 34 and lost 18 against that control.
- Of 44,913 trials whose entire target after the first word was absent as a
  contiguous sequence anywhere in training (excluding punctuation), joint chose
  876, pooled 864 and the original change 595. Two contributor IDs account for
  76 of the 86 overall joint wins against pooled. This is weak evidence for
  transfer to other writers.
- **Correcting one mistake could introduce others.** In the 53,239 multi-edit
  trials where latest-first erred before the last word, force the first wrong
  word to the reference once, then let the writer continue. This repaired 2,426
  later words and spoiled 3,054. Looking at entire remaining sequences instead,
  it repaired 1,082 and spoiled 836. This diagnostic alone uses feedback.
- With no further edit needed, direct and joint both chose 3,378 of 3,536. With
  one needed, they chose 4,366 and 4,390 of 10,323. Joint gained 120 and
  lost 96. Exact matches say little about plausible alternatives or intentions.

## How to reproduce

Use the [prepared Tatoeba split](../../corpus/tatoeba.md) and
[earlier pair observations](../../utterances/). Those studies used the same test
split. Here the [plan](plan.md) and experiment code were fixed after development
and before scoring test. Run from the repository root.

```sh
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.utterances.observe --build
python3 -m ai.training.utterances.changes --mode after
python3 -m unittest ai.training.allpairs.construction.test_search
python3 -m ai.training.allpairs.construction.triples
python3 -m ai.training.allpairs.construction.panel test
python3 -m ai.training.allpairs.construction.score test
```

The [counts](counts.tsv) give proposal totals (`pool`), reachable cases (`hit`),
selections (`pick`) and paired changes by hidden edit count. `new` restricts to
unseen endings. Substitute `dev` in both final commands for development.
Generated tables stay under `tmp/symbols/allpairs/construction`.

1. [Select sources](panel.py) by matching every three-hole frame after the first
   word, preserving the other words and final mark. Use the first simple 7–10
   word test row per linked group and one qualifying donor per edit count as
   specified in the plan. A simple row has words starting with a letter or
   digit, then a period, question mark or exclamation point. Case folds
   throughout. The 69,471 trials include only 58,388 distinct donor and
   replacement combinations. Trials can also share a target.
2. [Collect evidence](triples.py) using the paper's
   [alignments](../../../symbols.md) extended to changes. In distinct simple
   4–12 word training rows, group by agreement outside two or three ordered
   slots. Discard groups larger than eight. Count both directions of each row
   pair. For two slots the first must change. For three the first two must
   change, with the first predicting the second under the two-slot rule. Pool
   positive distances. Count unchanged final slots too. A decision needs at
   least two votes and a strict majority. This gives 100,292 joint decisions or
   80,730 when dropping the second substitution from the key.
3. [Enumerate](search.py) every left-to-right path. At each position copy or
   accept any applicable decision. Each actual change may serve as an origin for
   later positions. Keeping a word adds no origin. This reaches closure within
   the row because dependencies point forward and a position is written once. No
   draft becomes a training witness. Veto allows only copying when applicable
   decisions disagree. The matched control takes each recursive set of edited
   positions and its draft count, filling those positions in product order,
   direct change first then decreasing summed winning votes across origins, ties
   by training word ID. Match the chosen sites separately.
4. [Score](score.py) choices independently of reachability. Copy when no
   decision applies. Joint and pooled prefer three-slot evidence after a
   directly supported second change. Joint uses the latest applicable partner.
   Both fall back to earliest-first. These explicit rules cannot insert words,
   change length, recover arbitrary unrelated differences or choose the source
   in open writing.
