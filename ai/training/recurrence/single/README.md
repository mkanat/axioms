# What a single longer match changes

The [original comparison](../README.md) required training evidence on three
different pages for every literal ending of the prompt. Dropping that
requirement gave **29,903 more exact continuations** out of 2,774,261. A single
long match can carry a great deal of information. This change alone matters more
than any of the rules here for moving phrases.

There is still a gain from attending to an earlier part of an opening. Starting
with that stronger literal writer and sometimes changing its answer raised exact
six-token agreement from **196,881 to 200,425** (7.097% to 7.224%). It gained
5,081, lost 1,537 and changed 114,364 other wrong answers into different wrong
answers. The net gain was positive on 1,948 test pages and negative on 796. A
page can contribute many related cuts.

## Comparing a continuous match with two separated matches

Use the
[paper's alignment of Collections](../../../symbols.md#alignment-of-collections).
Suppose the entire opening is `X P`, where X is a proposed initial phrase and P
is everything seen since. The following two observations can both be made
without knowing the next word.

- **W** is the length of the longest continuous ending of the visible text found
  in a training introduction. Call its most frequent whole continuation **One**.
  Call the earlier comparison requiring three supporting articles **Three**.
- **L** counts the matching positions at both ends of P in an
  [Exact first alignment](../structure/README.md). These preserve the original
  two origins after X and at the cut. X can match a different opening Y. Allow
  one intervening interval to vary. Count no position twice. Prefer an exact P
  where possible. X itself contributes nothing to L.

When the [original eligibility conditions](../plan.md) are met, take the Exact
first answer if **L > W or the winning proposal calls for X to return**. One
supplies everything else. A single vote may suffice. As before, a vote for a
return of Y in the training article stands for a return of X, including when
only its first part fits. The count of voters concerns the whole proposed
continuation before spelling out X. The first contributing site decides ties.
The width condition allows choosing a different literal answer even when X never
returns.

We fixed this rule [on development](plan.md) before evaluating the new
combinations on test. The earlier alignment and three-page outcomes were already
known. An independent count of One on test arrived after recording the plan,
before scoring the combinations. Use these results as comparisons on reused
pages.

## How often did the continuation match?

| Whole reply at every cut                       | Development six |    Test six | Test after overlap check |
| ---------------------------------------------- | --------------: | ----------: | -----------------------: |
| Opportunities                                  |       2,798,816 |   2,774,261 |                2,626,432 |
| Three                                          |         168,920 |     166,978 |                  117,842 |
| One                                            |         197,940 |     196,881 |                  136,822 |
| Original Prefer calls to Move, else One        |         199,840 |     198,778 |                  138,560 |
| Exact first where eligible, else One           |         200,654 |     199,457 |                  139,305 |
| **L > W or X returns, else One**               |     **201,597** | **200,425** |              **139,987** |
| Same switches, count literally                 |         199,306 |     198,214 |                  138,087 |
| Same switches, insert X after the literal vote |         201,034 |     199,785 |                  139,393 |

The last column excludes introductions found wholly or in runs of 32 or more
tokens in any training paragraph, including bodies. It costs 147,829
opportunities and 60,438 exact hits for the selected rule. Template reuse
matters. The gain over One persists at 3,165.

- On the **157,311** test cuts with a switch and six real tokens remaining, One
  got **9,439**, the selected writer **12,983**. Taking just the first switch
  per page before requiring six remaining gives **1,296 vs 1,898** on 26,461
  pages.
- Giving the same selected observations a literal vote added 1,333 over One.
  Substituting X after choosing the literal answer added 1,571 more. Allowing
  returns to combine in a vote added a further 640. The total contribution from
  changing how these sites write is **2,211**. The last two controls have access
  to the moving rule's choice of **when** to switch.
- On **all 231,001 eligible cuts** with six tokens ahead, the stronger control
  got 25,013, the aligned literal vote 25,375 and the aligned moving vote
  27,589. The advantage from better literal sources alone fell from 2,875 over
  Three to **362** over One. The 2,214 from changing what the sites vote for
  remains identical. There is no dependence on a return winning the ballot in
  this selection.
- Requiring L ≥ W alone gave **200,350**, just 75 behind. Requiring L > W alone
  gave 199,334. The ranking of closely competing switches is less compelling
  than the gain over keeping One throughout.
- Of 1,862,140 openings whose next six tokens were absent from training
  **introductions**, **1,882** were recovered on 667 pages. The absence of a
  literal continuation in these data is a condition on the withheld answer. See
  the [larger exposure check](../structure/README.md) for the distinction
  between an introduction, an article and a repeated pattern.

## A vote for the next position or the whole answer?

For the column comparison count the next position first, keep matching
observations and repeat. Apply the same length comparison using the return
decision of that writer. One also chooses by column in this comparison.

| Test method              |         First |         Two |       Three |         Six |
| ------------------------ | ------------: | ----------: | ----------: | ----------: |
| Available                |     3,154,827 |   3,027,590 |   2,963,994 |   2,774,261 |
| One whole                |     1,138,152 |     579,885 |     392,476 |     196,881 |
| With exchanges           |     1,143,639 |     586,225 |     398,004 | **200,425** |
| One by column            |     1,255,508 |     637,127 |     416,171 |     193,669 |
| With exchanges by column | **1,258,157** | **641,894** | **421,058** |     197,296 |

First includes End. Longer horizons require that many real reference tokens. The
whole vote recovered 3,129 extra sixes compared with the corresponding column
rule, while the column rule recovered 114,518 extra first positions. Even the
latter chose the author's next position only 39.88% of the time. These are exact
coincidences, with punctuation included and case folded. They cannot tell how
many different completions make sense.

## Replay

Use the [original ledgers](../reproduce.md) and
[aligned controls](../structure/reproduce.md), including `.exact.tsv`. From the
repository root with Python 3.14 and a C++20 compiler run

```sh
sha256sum -c ai/training/recurrence/single/before.sha256
python3 -m unittest ai.training.prose.test_positions ai.training.recurrence.single.test_replay
for split in dev test
do
    python3 -m ai.training.prose.literal.prior "$split"
    python3 -m ai.training.recurrence.single.replay "$split" >"tmp/symbols/$split-single.txt"
    cmp "tmp/symbols/$split-single.txt" "ai/training/recurrence/single/$split.txt"
done
sha256sum -c ai/training/prose/literal/earlier.sha256
```

[The literal pass](../../prose/literal/prior.py) also checks every Three
decision against the parent ledger. [The join](replay.py) uses the
[shared positions](../../prose/files.md) in a private working directory. Here
`.rows` contains only the original full-article overlap flag. The `.six` table
uses the existence of a match of width six or more **at the sixth following
position**, exclusively for scoring. Its witness need not be the earliest one.
Neither file is read by the selector.

The [development](dev.txt) and [test](test.txt) rows list the reference writer
first. `issued` counts every switch including an unchanged answer. `first_page`
takes the first such cut per page. `full` counts an exact answer through six
positions or earlier End. `no_prior_32` uses only runs already visible in the
prompt. `word` requires an alphabetic next token. `longer_return` is the primary
rule here. `match` accepts equal L and W, `longer` requires strictly more and
`return` requires a proposed return. `shared` also requires two votes. `earlier`
retains the original Prefer calls to Move and otherwise takes Exact first when
eligible.
