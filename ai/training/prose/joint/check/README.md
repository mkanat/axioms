# How much does the order of earlier Masses matter?

On [34,488,176 development openings](development.md), the literal One column
matched 10,950,083 next positions. An earlier occurrence at the same distance
from the opening raised this to 10,957,314. Requiring agreement with the **set
of matching positions** gave 10,961,831. Separately requiring agreement with the
**longest uninterrupted ending** gave 10,961,847. Each of these two checks
gained about 0.034 percentage points over One. The 42,938 changes both endorsed
accounted for 11,738 net gains, almost the whole improvement.

The [two absence checks and a paragraph screen](distinct.md) left 51,722 changes
where the earlier Mass had never lined up with the complete ending and the
proposed word had never followed it. Here the primary rule dropped from One's
6,923 matches to 6,269. Requiring the set of positions to agree gave 9,180
matches and requiring the longest ending gave 9,194.
[Three examples](examples.md) show how a second vote could help or mislead. We
chose these comparisons in stages during development and
[fixed them for the unseen articles](checkpoint.md) separately from the original
writer and the live selections.

Against [the selected writers](stronger.md), the two confirmations with the
stronger fallback differed by one correct word across all openings. The combined
writer was 86,865 ahead of the better count. On the 126,065 original changes,
both confirmations narrowly led combined. That advantage disappeared when
counting just the first change per article.

## How a change is made

The [joint writer](../plan.md) can offer any observed next Mass, including End.
It starts with One's choice after the longest known continuous ending of width
W. It also aligns earlier occurrences of a visible Mass X at the same signed
distance d. Choose the least frequent known Mass at distances W+2 to eight,
favoring the nearer position on ties. Keep One when there is no such Mass or it
occurs more than 2,048 times in training. Let K count matching positions among
the final eight in one training occurrence including X. Let F count consecutive
matches from the last visible position back towards X, stopping before X. The
writer prefers the most K, then the most F, then the most votes, then the
earliest surviving occurrence. It uses that answer when K ≥ W+2 and F ≥ 1. We
call this **passing**. A proposal **changes** the answer only if it passes and
differs from One.

The [paper](../../../../symbols.md#alignment-of-collections) gives us a way to
check what the order contributes. Move earlier words, retaining X and the last
visible Mass. Compare first choices with the same original author's next Mass.
This distinguishes losing enough matches to stop passing from reaching a
different answer with similar evidence. An observed spelling in a position
supplies evidence of Mobility. Whether another spelling there would preserve
Meaning remains open.

The paper's
[set of positions](../../../../symbols.md#2-similarity-by-set-of-positions)
records the places a symbol occupies relative to an origin. Here we fix an
earlier X and proposed Y, and ask which other visible Masses occurred in their
observed positions relative to both. One occurrence can supply many matches or
different occurrences can supply one apiece. Counting those positions and asking
whether the most supported answer agrees with a single observed Collection are
experimental choices.

## Development observations

The [development report](results/dev.txt) gives all order comparisons. Decisions
about which controls to add were made in stages on development. The
[small rehearsal](results/pilot.txt) has its own training and scoring files.

### A reflection can change eligibility

[Reverse](design.md) every free position among the final eight, retaining W, d,
X and the final visible Mass. Score each direction with its own decision to
pass, keeping One otherwise. These cuts exhaust the cases where at least one
order passes.

| Order passing |    Cuts | One correct | Ordinary correct | Reversed correct |
| ------------- | ------: | ----------: | ---------------: | ---------------: |
| Ordinary only | 154,800 |      40,360 |           47,516 |           40,360 |
| Reversed only |   9,259 |       1,531 |            1,531 |              972 |
| Both          |  14,293 |       2,563 |            2,638 |            2,171 |

Of the 14,293 shared opportunities, ordinary won 952 and lost 485 to reflection.
Counting just the first such opportunity per article gave 664 wins and 309
losses on 9,203 articles. On the 5,673 actual rearrangements where **both orders
also had equal K and F**, ordinary got 647 right and reversal 576. One got
**961**. Matching the winning count, total support, tie flag and number of
alternatives as well left 2,438 openings, with 332 ordinary hits, 317 reflected
and 444 for One.

### Reconsidering a proposed change

[Keep One](follow.md) when a genuine reflection also passes with equal or
greater (K,F). On 126,065 actual changes this withheld 5,288, recovering 659
correct choices and losing 285. This net **374** includes an effect of selecting
weak ballots. Withholding an equally large subset within each group of identical
ordinary evidence would give an expected **323.237** net. The groups use W, d,
K, F, winning count, total support, tie and number of distinct choices.

Keeping One when the ordinary winner tied recovered a net 2,080. Adding the
reflection check to that choice gave 2,237, against a mean of 2,186.296 for the
matched subsets. Withholding every change where a genuine reflection passed lost
a net 73. The table under `[hold]` includes first changes per article and groups
where withholding only some changes was possible.

### Compare every other order

Use 4,096 [sampled changes](follow.md), selected **because the actual order
changed One**. The 2,457,409 distinct alternative orderings hold X, d, W and the
literal fallback fixed. Give one unit to each cut, divided equally among its
alternatives. The decimal counts are exact expectations rounded to three places.
The strict subset additionally preserves the final W+1 Masses and would
independently choose X at d again. Keeping W+1 preserves both the longest
continuous match and the reason it cannot extend. Each row requires at least one
alternative meeting its conditions.

| Alternative required                        |  Cuts | Other orders | One correct | Original correct | Expected correct |
| ------------------------------------------- | ----: | -----------: | ----------: | ---------------: | ---------------: |
| Any rearrangement                           | 4,096 |    2,457,409 |         544 |              738 |          576.525 |
| Strict                                      | 3,922 |       99,560 |         519 |              683 |          629.746 |
| Strict and changes One                      | 2,805 |       42,692 |         349 |              482 |          467.886 |
| Also same K and F                           | 1,919 |       18,407 |         239 |              194 |          197.620 |
| Also same vote totals, tie and choice count | 1,743 |       10,454 |         219 |              175 |          177.864 |

Even in the strict subset the alternative passed at an expected 1,156.970 of
3,922 cuts. The ordinary order passed every time by selection. The
[additional comparisons](comparable.md) impose the same change requirement on
the alternative. Now a correct One forces **both** changes to miss.

Among 1,026 cuts admitting a strict change to a different Mass, the ordinary
order had 81 hits, against an expected 39.759 from such rivals and 114 for One.
Matching K, F and the whole ballot left just 273 such cuts. Ordinary got 9, the
rivals an expected 10.933, One 32. These small numbers do not resolve a
preference between equally supported orders. The ordinary advantage in the
larger comparison includes differences in eligibility and ballot strength. The
subsets contain different prompts, so subtracting rows cannot isolate a causal
contribution. There is no gold continuation of a rearranged prefix.

### Withhold a training observation

[Remove](deletion.md) the earliest winning occurrence, or all placements offered
by its training article, before applying the same rule again. Leave W, d, X and
One fixed. These are removals from the joint observations alone. The
[development counts](results/dev_deletion.txt) come from 4,096 original changes,
with 4,073 different training articles supplying the earliest winning
occurrence.

| Original support for the chosen Mass at the winning K and F |  Cuts | One correct | Original correct | Remove occurrence | Remove article |
| ----------------------------------------------------------- | ----: | ----------: | ---------------: | ----------------: | -------------: |
| One occurrence                                              | 3,482 |         476 |              517 |               415 |            417 |
| More than one occurrence, one article                       |    32 |           1 |                9 |                 9 |              0 |
| More than one article                                       |   582 |          67 |              212 |               200 |            201 |
| All                                                         | 4,096 |         544 |              738 |               624 |            618 |

Support in more than one article accounted for 145 of the 194 net gains on this
sample. Removing the earliest winning occurrence left the same choice at 484
openings. Removing its article did so at 462, of which 42 recovered the same
word at weaker support. The new match fell short of the condition at 2,356
openings, was silent at 26, and had no legal placement at 20. A further 124
returned to One's word on their own. The remaining 1,108 offered a different
word. Keeping only choices with support across articles would give 689 hits,
losing some useful single occurrences. Separate articles can share phrasing, so
repetition across them alone cannot establish independent uses of a word.

### Hide earlier identities

[Hide one position](constraint.md) outside the W ending and distinct from X.
Replace the Mass by an unseen identity, preserving all distances. W, d and X
remain unchanged. Among 4,096 sampled changes there were 18,235 ways to do this.
At 1,329 openings, at least one removal changed the raw choice. At 1,956, at
least one left the raw word intact but made it fail the condition. These groups
can overlap.

[Hiding every such position at once](results/dev_constraint.txt) leaves only X
and the W ending. The raw vote then has at most W+1 matches. It can never pass,
but still got 790 choices right, against 738 with the actual order. Using this
smaller vote to **confirm** the primary choice and retaining One on disagreement
got 852 right. We selected this comparison after seeing the development results.

The [stability comparison](stability.md) checked the same openings against all
the earlier-origin writer's rules. Confirmation withheld 1,732 changes. That
recovered 233 correct choices and lost 119, with 232 articles ahead and 117
behind. Withholding equally many, matched on the ordinary ballot plus One's
first-column tie and single-vote status, would give an expected net gain of
50.212 against the observed 114. The [paired results](results/dev_stability.txt)
include all the controls.

### Which second vote?

After seeing that the raw smaller vote and the existing nearest vote got similar
counts, we [asked](agreement.md) whether simpler checks suffice. For example,
consider any Y supported by a placement of X. Record every other distance with a
matching Mass at **any** placement of X and Y. The cells vote prefers the
largest such set, then the greatest number of contributing occurrences. Now
require the winning Mass to agree with the primary choice, keeping One
otherwise.

| Check for retaining the primary change                               | Correct on 4,096 | Correct on first sampled change in 3,880 articles |
| -------------------------------------------------------------------- | ---------------: | ------------------------------------------------: |
| Always retain                                                        |              738 |                                               703 |
| Require one extra match beyond the primary condition                 |              814 |                                               766 |
| Retain the same raw answer after hiding each earlier word separately |              834 |                                               795 |
| Agree with the smaller vote                                          |              852 |                                               811 |
| Agree with X and the final visible Mass                              |              860 |                                               820 |
| Agree with nearest                                                   |              868 |                                               825 |
| Agree with cells                                                     |              892 |                                               847 |
| Always retain One                                                    |              544 |                                               513 |

The [second-vote results](results/dev_agreement.txt) distinguish a crucial
special case. When X ever occurred at −d with all W final positions matching,
the smaller vote and the nearest vote are identical by construction. **Every
difference** was on the 2,693 changes without such a placement. There, the
smaller vote gave 523 correct decisions including fallbacks, nearest 539, cells
548, and the original rule 429.

We chose cells for [a broader comparison](confirm.md) after seeing these
numbers. The [full development count](development.md) includes all ten
confirmations, the remaining articles and the overlap of the two leading
decisions. Any of the comparison writers might also have improved a choice on an
opening excluded from this sample. These checks concern whether to retain
primary changes, so the ordering of their hit counts cannot rank the writers
across the whole corpus.

## What the independent check covers

- [Pilot replay](replay.py) reads raw case-folded paragraphs. It reconstructs
  every W and eligible origin on 75,452 openings, then checks all ten methods
  including silence, support counts, ties, number of alternatives and earliest
  winning address. The [mask check](masks.cpp) exposes the production position
  sets for direct comparison with the independently computed ones. Both sets
  matched their independently reconstructed counterparts at all 7,246,846 legal
  placements. Of 61,807 selected origins, 597 had no legal forward placement.
- The [suffix challenge](challenge.py) reruns both writers with each opening
  isolated, retaining only its last eight positions and renumbering unseen
  spellings. One run ends immediately. Another adds seven unrelated positions,
  reverses paragraph order and uses two workers. All joint ballots and absences
  were unchanged. Clipping shortened W at 3,408 already ineligible cuts. The
  check compares full literal ballots where clipping preserves W.
- The [full-size sample](collect.py) takes one deterministic ordinal per
  equal-sized stratum from each of 8,192 openings, 4,096 selections and 4,096
  changes, then removes duplicates. A [single training scan](collect.cpp) counts
  Masses directly and extracts all occurrences for those origins, with no
  posting lists. It also checks continuous endings up to length seven, enough to
  exclude further eligible origins. The [independent replay](sample.py) agreed
  on all 16,378 sampled development cuts, including 9,094 with origins, 8,779
  different origin spellings and 5,398,897 legal placements.
- The [full count](count.py) checks each activated address, all six recorded
  positions through any earlier End for every changed reply, and the occurrence
  of the last five visible Masses followed by the author's or writer's next
  Mass. It uses the shared article and overlap tables. It verified 15 groups and
  every recorded primary article row. At 34,488,176 development cuts the primary
  rule passed 169,093 times. It moved One from 10,950,083 to 10,957,314 exact
  next positions, with 23,325 gains and 16,094 losses. A total of 9,074 articles
  improved and 7,336 declined.
- For [every order](orders.cpp) the [checker](orders.py) verifies the number of
  distinct arrangements and the number preserving the ending and origin. It
  checks both original and reflected ballots against the filed choices at each
  sampled cut. At four predetermined cuts it also replays every order in Python,
  2,340 ballots on development. No comparison is a second full training run of
  the entire writer.

## Reproduce

Use Python 3.12 or later, a C++20 compiler named `g++`, and a little-endian
machine. From the repository root prepare the [prose files](../../files.md),
then [run the joint writer](../reproduce.md#position-observations), emit its
primary changes and produce the [review tables](../review.py). The check needs
the literal One table, overlap rows and the shared training text. It stores raw
excerpts and working tables only under `tmp/symbols/prose/joint/check/`.

Run the rehearsal separately if its files are available. For the full audit, set
`split=dev` or `split=test` to match the filed decisions and reports.

```bash
d=ai/training/prose/joint/check
m=ai.training.prose.joint.check
sha256sum -c "$d"/*.sha256
python3 -m unittest discover "$d"
# Optional rehearsal
python3 -m "$m.run" pilot
cmp "$d/results/pilot.txt" tmp/symbols/prose/joint/check/pilot/report.txt

split=dev
out=tmp/symbols/prose/joint/check/$split
python3 -m "$m.run" "$split"
cmp "$d/results/$split.txt" "$out/report.txt"
for stage in deletion constraint stability agreement
do
    python3 -m "$m.$stage" "$split" issue
    python3 -m "$m.$stage" "$split" report > "$out/$stage.txt"
    cmp "$d/results/${split}_$stage.txt" "$out/$stage.txt"
done
python3 -m "$m.confirm" "$split" > "$out/retrieval.txt"
cmp "$d/results/${split}_retrieval.txt" "$out/retrieval.txt"
python3 -m "$m.confirm_report" "$split" > "$out/confirm.txt"
cmp "$d/results/${split}_confirm.txt" "$out/confirm.txt"
python3 -m "$m.distinct" "$split" > "$out/distinct.txt"
cmp "$d/results/${split}_distinct.txt" "$out/distinct.txt"
python3 -m "$m.verify" "$split"
python3 -m "$m.verify_distinct" "$split"
```

The [illustration reader](examples.py) uses the development selection from
`distinct` and the local index. Run it with `python3 -m "$m.examples"`. For the
[stronger sample comparison](stability.md#stronger-literal-choice) and
[secondary comparison on all cuts](secondary.md), first issue the shared literal
`strong_next` and the joint `rare_next`, `gap_next` and `next` files.

```bash
python3 -m "$m.stability" "$split" strong > "$out/strong.txt"
cmp "$d/results/${split}_strong.txt" "$out/strong.txt"
python3 -m "$m.secondary" "$split" > "$out/secondary.txt"
cmp "$d/results/${split}_secondary.txt" "$out/secondary.txt"
python3 -m "$m.branches" "$split" > "$out/branches.txt"
cmp "$d/results/${split}_branches.txt" "$out/branches.txt"
```

In the [secondary table](secondary.py), `kept` counts retained original changes.
Of those, `same` already agree with the selected literal choice. `confirmed` and
`rival` are exact matches, with paired gains and positive article signs favoring
the first. `old_cells` and `old_nearest` keep One on disagreement. The remaining
controls use the stronger fallback. The [paired scorer](secondary.cpp) reads no
training words. The [source comparison](branches.md) uses these same groups and
the saved writer replies. Its firsts are determined before separating the
sources of the combined reply.

The initial audit reads the training text sequentially and later looks up the
selected ordinary and reflected addresses. The ten corroboration checks reuse
known proposals and the initial scan's retained intervals. For remaining words
they read each needed 4 KiB block once in increasing order. On
[development](results/dev_retrieval.txt), 679,209 of 1,260,650 requests reused
activated choices. After deduplication another 61,840 addresses were available
in retained intervals. The remaining 299,365 addresses required 239,665 training
blocks.

A missing record in a `with_*` ledger means keep One. Files `with_cells` and
`with_nearest` are separate decisions. The [cross-check](verify.py) compares all
ten sets of sample decisions and novelty counts with the separate audit tables
under `results/`. The [paired count check](verify_distinct.py) verifies the
overlap of the two confirmations, including the firsts per article in each
subgroup. An article can have a first cut in several subgroups.

The report also includes `first_` rows for one eligible opening per article. In
`[count]`, the columns after the label are pages, cuts, passes, changes, One
hits, new hits, gains, losses, pages up, pages down, maximum and minimum article
difference. In `[orders]`, `mean_` means the sum of within-opening proportions.
In `[comparable]`, `by_order` weights each distinct arrangement equally within
an opening and `by_word` weights each distinct next Mass equally. The paired
wins and losses use `by_order`.
