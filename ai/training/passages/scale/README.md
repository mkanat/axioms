# Does earlier writing still help at full training size?

Yes, especially when it repeats a short sequence. Even after 2.38 billion
training tokens, preferring the earlier book at equal alignment strength raised
two-sided recovery from **36.94% to 39.12%** and next-position recovery from
**23.78% to 25.18%**. But when an author used a different continuation after the
same two origins, this preference forced a miss. The benefit also varied with
where we sampled the paragraph.

[The passage experiment](../README.md) used the first 304 complete WikiText
training articles. This follow-up keeps the same test blanks, grows training to
all 28,472 articles, and independently repeats the comparison on PG-19 up to all
28,600 training books. We also remove the right origins and test an open
continuation that can include punctuation and a paragraph end.

[Continue for several positions](steps/README.md) to try the writer, see
individual witnesses and inspect why it can repeat the same words forever.

## Which observations guide a choice?

In [Similarity from Symbols](../../../symbols.md), positions measured from
different origins supply evidence of Mobility. Here the question is whether the
same signed positions elsewhere in the current document constrain the Mass at
zero. We do not give the procedure Meaning labels. These decisions about
strength, counts and priority extend the paper.

- **Blank.** Use `A L ___ R B`. The target is +2 from `A`, +1 from `L`, −1 from
  `R` and −2 from `B`. Search alphabetic Masses matching at least one adjacent
  origin. Keep the occurrences matching the most positions in the same
  paragraph, breaking ties by how many adjacent positions match.
- **Left.** Use the identical test positions but only `A L`. This still tells
  the procedure the answer is an internal alphabetic Mass.
- **Open.** Choose a separate cut after one or more tokens, possibly the whole
  paragraph. Use only the last two visible origins. Count any next Mass,
  including punctuation and a paragraph end. End cannot supply an origin. Both
  one-sided tasks require the nearest origin to match, using both positions
  together whenever possible.

Use the strongest occupied positions separately in training, the earlier
document and its most recent two paragraphs. The **training** choice takes the
most frequent Mass at those training positions. **Document** compares alignment
strength and takes the local choice at equal strength. Neither uses the next
paragraph. The other rules build on the same evidence.

- **Recurrence** restricts the training candidates to any Mass observed earlier
  in this document if possible. **Joint** first restricts them to Masses also at
  the best local positions. Both rank by training counts.
- **Agreement** uses the Joint intersection when available, even with a weaker
  document alignment. When the sets are disjoint it takes the local choice if
  the document is at least as strong, preferring the most recent two paragraphs
  on a tie with the whole document. Otherwise it uses Recurrence.
- **Restricted** is a [follow-up](strength.md) to Agreement. Keep the training
  choice whenever local alignment is weaker. Compare the full pair of counts,
  including the adjacent-position tie break.

We [specified the main comparison](plan.md) after seeing the earlier
million-token results. The test documents have also been used in other
experiments. Restricted, the separate [tie check](ties.md) and additional
controls are exploratory.

## Trial design

Training and evaluation use distinct documents within each source. The
[corpus guide](../../corpus/README.md) gives the selection rules. For PG-19 the
[overlap screen](../../corpus/overlap.md) excludes 41 test books with long
matches to training. Shorter and edited matches can remain. The test contains 59
articles and 59 retained books.

Every paragraph of at least six tokens is eligible for Open. A fixed hash of the
document and original row chooses the cut. For Blank and Left, select one
internal alphabetic position by the original WikiText hash when there is one.
Use the published WikiText masks directly. Select before case folding. Include
punctuation in the position count. All tasks predict before adding the current
paragraph. In each history all earlier targets stay empty, preserving their
positions. Open has its own history. Unscored short paragraphs also supply
visible observations.

One correct top choice earns one credit. If _k_ choices tie for first and
include the author's Mass, give 1/_k_. A miss or abstention gives zero. This
measures exact recovery among many possible continuations. The same document can
contribute many dependent trials.

## How much do the right origins help?

Entries are percent of available credit on the test documents. Removing the
right origins from the same blanks costs the training choice 15.65 percentage
points on WikiText and 18.05 on PG-19. Open uses different cuts and eligibility,
so comparing it to Left cannot isolate the benefit of knowing the target type.

| Source   | Task  | Trials | Training | Recurrence | Joint | Document | Agreement | Restricted |
| -------- | ----- | -----: | -------: | ---------: | ----: | -------: | --------: | ---------: |
| WikiText | Blank |  1,952 |    37.21 |      38.15 | 38.55 |    39.51 |     39.81 |      39.57 |
| WikiText | Left  |  1,952 |    21.56 |      21.80 | 22.73 |    23.64 |     23.53 |      24.11 |
| WikiText | Open  |  1,952 |    22.63 |      22.31 | 23.31 |    24.74 |     23.87 |      24.98 |
| PG-19    | Blank | 75,028 |    36.94 |      37.06 | 36.60 |    39.12 |     37.54 |      39.01 |
| PG-19    | Left  | 75,028 |    18.89 |      18.91 | 18.81 |    20.71 |     19.08 |      19.91 |
| PG-19    | Open  | 75,082 |    23.78 |      23.84 | 24.02 |    25.18 |     24.13 |      24.72 |

The gain from the same local observations shrinks as training grows. Here each
entry is the change from training alone in percentage points. Add whole training
documents in source order. Keep the same prompts at every size.

| Source   |        Tokens | Blank Document | Blank Agreement | Open Document | Open Agreement |
| -------- | ------------: | -------------: | --------------: | ------------: | -------------: |
| WikiText |     1,000,757 |          +5.65 |           +6.60 |         +4.73 |          +4.97 |
| WikiText |    10,002,546 |          +3.69 |           +4.65 |         +2.59 |          +2.73 |
| WikiText |    99,203,929 |          +2.31 |           +2.60 |         +2.11 |          +1.24 |
| PG-19    |     1,031,750 |          +7.37 |           +7.84 |         +5.80 |          +5.01 |
| PG-19    |    10,138,740 |          +4.59 |           +5.07 |         +2.93 |          +2.27 |
| PG-19    |   100,039,482 |          +3.38 |           +3.17 |         +2.10 |          +1.14 |
| PG-19    | 1,000,041,002 |          +2.53 |           +1.40 |         +1.53 |          +0.43 |
| PG-19    | 2,379,580,332 |          +2.18 |           +0.60 |         +1.40 |          +0.35 |

## How widely do the gains hold?

These full-size comparisons count improved, unchanged and worsened documents.
The mean gives each document equal weight. The last column gives the range of
trial-weighted gains when omitting any one document. Both use percentage points
relative to training alone. The omission range measures sensitivity to one
document.

| Source   | Task  | Rule      | Up / same / down |  Mean |       Omit one |
| -------- | ----- | --------- | ---------------: | ----: | -------------: |
| WikiText | Blank | Document  |      26 / 30 / 3 | +2.43 | +2.12 to +2.54 |
| WikiText | Blank | Agreement |     32 / 16 / 11 | +2.74 | +2.31 to +2.87 |
| WikiText | Open  | Document  |      28 / 22 / 9 | +2.91 | +1.74 to +2.33 |
| WikiText | Open  | Agreement |     28 / 14 / 17 | +1.38 | +0.95 to +1.50 |
| PG-19    | Blank | Document  |       52 / 2 / 5 | +1.79 | +1.52 to +2.26 |
| PG-19    | Blank | Agreement |      26 / 0 / 33 | +0.46 | −0.27 to +0.71 |
| PG-19    | Open  | Document  |      38 / 1 / 20 | +1.57 | +1.00 to +1.50 |
| PG-19    | Open  | Agreement |      25 / 1 / 33 | +0.34 | +0.17 to +0.42 |

One book, volume II of _A System of Practical Medicine by American Authors_
(`pg45313`), supplied 8,367 blanks. Of these, 5,598 repeat a visible triple as
defined below. Agreement's gain on this volume alone, 629.24 credits, exceeds
its 447.71 across the test. Omitting it flips Agreement's blank gain to a
0.27-point loss. Document still gains 1.52 points.

The 32 retained development books give another check. On them Document gains
1.34 points on blanks but loses 0.03 on open cuts. Agreement loses 0.98 and 0.46
points respectively.

## Where does the extra credit come from?

Ask whether the visible document previously contained `A L ___`, `L ___ R` or
`___ R B` with any eligible filler. For a prefix use only the first of these.
After scoring, distinguish **repeat** (the answer was among those fillers),
**alternative** (only other fillers) and **new** (none). Here are the changes in
raw credits from training alone. A positive result in a large group can offset
many misses elsewhere.

| Source   | Task  | Earlier fills | Trials |  Document | Agreement |
| -------- | ----- | ------------- | -----: | --------: | --------: |
| WikiText | Blank | Repeat        |    403 |    +48.33 |    +67.72 |
| WikiText | Blank | Alternative   |    603 |     −4.33 |    −14.86 |
| WikiText | Blank | New           |    946 |     +1.00 |     −2.05 |
| WikiText | Open  | Repeat        |    221 |    +61.43 |    +69.91 |
| WikiText | Open  | Alternative   |    347 |    −25.00 |    −25.00 |
| WikiText | Open  | New           |  1,384 |     +4.83 |    −20.73 |
| PG-19    | Blank | Repeat        | 31,438 | +1,814.31 | +2,705.09 |
| PG-19    | Blank | Alternative   | 30,191 |   −171.59 | −2,042.06 |
| PG-19    | Blank | New           | 13,399 |     −7.75 |   −215.33 |
| PG-19    | Open  | Repeat        | 20,002 | +2,643.87 | +2,483.77 |
| PG-19    | Open  | Alternative   | 22,431 | −1,896.64 | −1,896.64 |
| PG-19    | Open  | New           | 32,649 |   +305.41 |   −325.30 |

With two left origins, if both match locally, training cannot match more
origins. Document can only select an earlier filler. Agreement either chooses
from their intersection with training or uses local evidence. Both get zero
credit when the author changes to a filler never used after that pair in the
visible document. A
[third origin](steps/README.md#when-does-an-extra-origin-help) can let a longer
training alignment override this choice.

Recovery of words absent from training matters less at full size. WikiText
blanks with unseen answers fall from 119 to 15. Seven of those 15 have appeared
earlier in the article. Document and Agreement each earn two credits. In PG-19
the corresponding count falls from 5,280 to 148, of which 69 appeared earlier.
Each rule earns five credits. Training abstains on only one PG-19 blank and
neither rule rescues it.

On PG-19 open cuts Document gains 737.32 credits on 54,155 alphabetic targets,
gains 634.97 on 17,621 other tokens and loses 319.65 on 3,306 paragraph ends.
Only 24.92 of the 1,052.64 net credits come from training's 160 abstentions.

## Does the document have to be intact?

Compare Document with the most recent two paragraphs alone (Passage), a
preference for Passage over Document over training on ties (Nested), and two
controls. Shuffled permutes visible alphabetic Masses within each earlier row.
Unrelated substitutes successive training rows, hiding one position where
possible. This matches the number of rows. It can cross training document
boundaries and, for PG-19's smallest cutoff, draw on later training books. The
table uses only full training. Entries are percent credit.

| Source   | Task  | Training | Passage | Document | Nested | Shuffled | Unrelated |
| -------- | ----- | -------: | ------: | -------: | -----: | -------: | --------: |
| WikiText | Blank |    37.21 |   37.75 |    39.51 |  39.47 |    36.36 |     37.13 |
| WikiText | Open  |    22.63 |   23.63 |    24.74 |  24.65 |    20.91 |     21.64 |
| PG-19    | Blank |    36.94 |   37.22 |    39.12 |  39.13 |    35.71 |     36.51 |
| PG-19    | Open  |    23.78 |   24.12 |    25.18 |  24.74 |    19.22 |     21.06 |

The original [independent cell rule](../README.md#how-the-evidence-is-used)
allows each signed position to have a different witness. It scores 38.04% on
WikiText blanks and 35.52% on PG-19. Requiring the positions of a local match to
occur together (Joint) gives 38.55% and 36.60%. Pooling document and training
witnesses gives 38.89% and 38.10%. Shuffled and Unrelated also lower Agreement's
scores, to 35.97% and 34.82% on WikiText blanks and 32.91% and 31.26% on PG-19.

## What should win a disagreement?

Two exploratory checks address different mistakes.

- **Keep stronger training matches.** On 36,794 PG-19 blanks where the document
  matches fewer positions or loses the adjacency tie but shares candidates with
  training, Agreement loses 1,036.81 credits. On another 25,706 with weaker
  disjoint local matches it loses 69.35. Restricted avoids both losses, raising
  the gain over training to 2.07 points, with 52 books improved, three tied and
  four worse. On WikiText it costs 4.64 blank credits relative to Agreement,
  though it helps both prefix tasks.
- **Demand more local witnesses for a tie.** On open cuts,
  [require a single Mass supported by at least two earlier paragraphs](ties.md)
  before giving the document an equal-strength tie. This recovers 1,818.40
  credits on changed PG-19 fillers but costs 2,225.29 on repeats and 266.82 on
  new pairs. The net loss is 673.72 credits. WikiText loses 23.26. Requiring two
  paragraphs alone gains 222.15 credits on PG-19 but loses 21.74 on WikiText.

## Where in a paragraph does the document help?

After scoring, split the 54,155 PG-19 Open trials with alphabetic targets by
location. Separate paragraphs shorter than 16 tokens. For longer paragraphs,
**start** has fewer than eight tokens before the cut. **Finish** has fewer than
eight after it, counting the target. **Middle** has at least eight on each side.

| Location | Trials | Training % | Document % | Change in credits |
| -------- | -----: | ---------: | ---------: | ----------------: |
| Short    |  9,795 |      14.19 |      18.99 |           +470.43 |
| Start    |  8,075 |      15.24 |      17.79 |           +205.41 |
| Middle   | 29,015 |      17.69 |      17.69 |             −0.46 |
| Finish   |  7,270 |      16.82 |      17.68 |            +61.94 |

The short paragraphs and edges account for the whole net gain on alphabetic
targets. In the middle, 28 books improve, two tie and 29 decline. Weighting
books equally gives +0.22 points there. On the development books the middle
loses 0.80 points per trial. Each paragraph contributes one cut, so short
paragraphs have more influence than they would under uniform sampling of
positions.

For a stricter comparison, keep only middle cuts with two alphabetic left
origins and an alphabetic target. Exclude any centered 16-token span observed in
training. For Blank and Left use the original target positions. The table gives
gains in percentage points over training. The excluded count refers to the final
span check only. Earlier occurrences within the test document remain available.

| Source   | Task  | Excluded | Retained | Document | Agreement | Restricted |
| -------- | ----- | -------: | -------: | -------: | --------: | ---------: |
| WikiText | Blank |       39 |    1,036 |    +1.42 |     +2.18 |      +1.46 |
| WikiText | Left  |       39 |    1,036 |    +0.84 |     +0.60 |      +0.87 |
| WikiText | Open  |       26 |      834 |    +0.63 |     +0.46 |      +1.40 |
| PG-19    | Blank |       57 |   24,420 |    +1.07 |     −0.43 |      +1.05 |
| PG-19    | Left  |       57 |   24,420 |    −0.27 |     −1.05 |      +0.01 |
| PG-19    | Open  |       44 |   19,754 |    −0.28 |     −1.35 |      −0.35 |

The gain on PG-19 two-sided blanks survives for Document. The one-position
prefix gains largely disappear. The 44 copied spans explain little of this
change. Before removing them Document already loses 0.27 points on Open with
both origins alphabetic in the middle. On the retained prompts, giving books
equal weight yields a gain of only 0.02 points. These groupings use the answer
and paragraph length after prediction. A writer given only the prefix cannot use
them to select a rule.

The [longer continuations](steps/README.md) revisit these same open cuts,
keeping six positions hidden in each earlier paragraph. They give a different
perspective on short Collections. Even where the first position gets worse, the
next three positions together can improve.

## What can be inferred about the symbols?

Here **Mass** is a case-folded token. Recurrence alone tells us that a Mass
appeared earlier. A stronger use of **Mobility** asks where it appeared relative
to other Masses. The shuffled controls preserve the inventory of visible Masses
but weaken exact recovery. The repeated triples and the changed fillers show
both the value and the cost of carrying an earlier positional restriction
forward.

The scores do not identify **Meaning**. An imprint repeated on several pages can
supply excellent positional witnesses without resolving a single ambiguity. Even
in the same book, the author can change what follows an otherwise familiar pair
of Masses.

## Reading the tables

- [Results](results.tsv) give raw credit by training size and group. `shuffled`
  and `unrelated` apply to Agreement. Columns with the `document_` prefix apply
  to Document. A dash means the comparison was not run for that row.
- [Paired comparisons](paired.tsv) give trial and document changes from training
  for Document and Agreement, including the ranges after removing a document.
  [Strength](strength.tsv) does the same for Restricted and breaks down the
  alignment strengths.
- [Location](location.tsv) separates alphabetic Open targets by cut location and
  by the two origins. [Sensitivity](sensitivity.tsv) gives the full results, the
  stricter interior comparison and the effect of omitting the document adding
  most Agreement credit on blanks. Columns ending in `_pp` use percentage
  points.

## Reproduce

[Prepare the sources](../../corpus/README.md) and build the
[position indexes](../../completion/README.md) once. Below, the first two
commands can be omitted when the indexes already exist. Both studies together
use about 3 GiB of scratch space beyond those files. The PG-19 overlap checks
read widely separated positions in about 18 GiB of mapped data. They can slow
down substantially when other jobs compete for memory.

```sh
python3 -m ai.training.completion.index wiki
python3 -m ai.training.completion.build_large pg19
mkdir -p tmp/symbols/passages/scale
g++ -std=c++20 -O3 ai/training/passages/scale/collect.cpp -o tmp/symbols/passages/scale/collect
python3 -m unittest ai.training.passages.scale.test_scale ai.training.passages.scale.test_analysis ai.training.passages.scale.test_followups
for corpus in wiki pg19
do
    for split in dev test
    do
        for stage in prepare check run report scope ties strength sensitivity location direct
        do
            python3 -m "ai.training.passages.scale.$stage" "$corpus" "$split"
        done
        python3 -m ai.training.passages.scale.direct "$corpus" "$split" --verify
    done
done
```

Run the [multi-position commands](steps/README.md#reproduce) to regenerate and
check all the published tables. Source text and the large scratch tables stay
under `tmp/symbols`. The combined tables are produced by
[archive.py](archive.py).

[prepare.py](prepare.py) gives [collect.cpp](collect.cpp) only visible origin
IDs, target eligibility and training boundaries. The counter scans training in
descending alignment strength. If one occurrence matches two different subsets
of equal strength, it also matches their union at higher strength. Therefore the
counts at the **first occupied strength** can be added without double counting.
Corpus frequencies choose which origin to look up first. They do not change a
witness, and a cutoff receives only earlier evidence.

[history.py](history.py) uses the same principle locally. A document's visible
questions determine which projections need storage. Only earlier masked
paragraphs can contribute counts. [run.py](run.py) records every method's signed
tie size, positive for a hit, negative for a miss and zero for abstention.
[report.py](report.py) retains exact fractions until output.
[scope.py](scope.py), [ties.py](ties.py) and [strength.py](strength.py) replay
the comparisons. [sensitivity.py](sensitivity.py) and [location.py](location.py)
group them after scoring.

[check.py](check.py) independently reconstructs candidates from individual
adjacent occurrences. It checks 64 questions per task, split and corpus with at
most 20,000 adjacent postings, at every training size. [direct.py](direct.py)
sends the training counts through the original passage code to check every
shared two-sided decision's signed tie size and triple classification at full
size and WikiText's first cutoff.
