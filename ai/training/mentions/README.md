# Which words belong together?

A passage about
[Thomas Dashwood](https://en.wikipedia.org/w/index.php?oldid=1331547614) reaches
`Corps as a temporary second`. Hide everything after `second`. Four earlier
articles use that visible sequence. All four supply **lieutenant**. What comes
next?

| What we line up                                | Earlier pages used | Next token | One witness                                                  |
| ---------------------------------------------- | -----------------: | ---------- | ------------------------------------------------------------ |
| Keep the original context through `lieutenant` |                  4 | `(`        | [Howard Harker](https://en.wikipedia.org/?curid=24383578)    |
| Start again at `lieutenant`                    |                 64 | `General`  | [Ripapa Island](https://en.wikipedia.org/?curid=5375448)     |
| Start again at `second lieutenant`             |                 64 | **`in`**   | [Edwin A. Pollock](https://en.wikipedia.org/?curid=12321268) |

The passage continues `lieutenant in September 1915`. Three of the original
witnesses had a parenthesis, the
[fourth](https://en.wikipedia.org/?curid=32969358) had `on`. **Changing the
origin lets the writer put together words it never observed in this
combination.** Across the experiment, keeping the original context usually
worked better.

[Similarity from Symbols](../../symbols.md) suggests a way to discover such an
origin. Align repeated Masses at the start of an article. Look for positions
where the neighbors change. Treat the stretch between two proposed boundaries as
a Collection. Now use its right edge as zero and inspect column +1. Those
positions give evidence about **Mobility** relative to the whole Collection. The
word `lieutenant` can begin a longer rank, while `second lieutenant` can already
name the whole rank. An editor's link lets us check one external choice about
**which words form the reference**. Its extent alone cannot establish the
Meaning.

We used all **3,559,279,376** training tokens in
[6,249,159 English Wikipedia articles from 2023](../corpus/articles/README.md).
For evaluation we sampled one paragraph in sixteen by hash in a
[separate May 2026 snapshot](../corpus/links/README.md). The test has 30,886
paragraphs with 2,159,565 tokens. None of their 20,322 page IDs occurred among
the earlier training pages. The predictors saw only prose, without the links,
titles or destinations. We preserve paragraph breaks and treat article starts as
additional origins.

With both sides visible, adding evidence from article openings to a capital run
raised exact agreement with editors from **65.93% to 70.83%**. With only the
left side visible, requiring witnesses to agree on the end of a proposed
Collection lowered next-token accuracy from **28.13% to 27.35%**.

## Read both ways from one word

At each position try every span of up to eight tokens containing that word.
Preserve the longest admitted span, preferring the earliest left edge at a tie.
Without evidence for a longer answer, keep one word. After saving every choice,
take one alphabetic word per editorial link by a separate hash. This includes
the first word, last word and positions in between. Of 77,447 extracted links,
1,770 lacked an alphabetic word.

We repeated the [opening study](../boundaries/README.md) on the earlier
introductions. At positions two through four, four Masses showed the greatest
excess of distinct neighbors on the left over the right. They were `(`, `is`,
`may` and `,`. Skip the common first word `the` when another token follows. From
there take one to eight tokens before the first qualifying break. This yielded
5,418,898 inferred openings.

Consider the `R` in
[Rare groove](https://en.wikipedia.org/w/index.php?oldid=1343138627). Reading
both ways, a capital run gives `R`. The complete spelling `R & B` occurred
70,124 times. It was never an entire inferred opening. It **started** 10
openings and **ended** 24. Requiring support at both edges recovers all three
tokens.

The table counts exact agreement on **both edges**. The clear columns exclude
repeated paragraphs and any training match to nine tokens covering the anchor,
or the whole paragraph if shorter. The last two columns restrict the clear
multiple-token set to all-lowercase expressions and to anchors with text on both
sides inside the expression, respectively. A capital run must fail on every
all-lowercase multiword expression.

| Rule                                          | All 75,677 | Single 24,371 | Clear multiple 38,423 | Lowercase 5,904 | Interior 5,457 |
| --------------------------------------------- | ---------: | ------------: | --------------------: | --------------: | -------------: |
| Longest spelling seen anywhere                |      2,534 |           570 |                 1,858 |             155 |            373 |
| Frequent joins with varying neighbors (Move)  |     28,264 |        19,487 |                 7,002 |             528 |          1,012 |
| Whole opening with lengths rotated (Rotate)   |     34,715 |        21,817 |                 9,626 |           1,167 |            618 |
| Whole opening (Lead)                          |     43,758 |        22,627 |                15,699 |           1,562 |          1,827 |
| Start and end support (Shared)                |     44,522 |        22,160 |                16,578 |           1,859 |          1,871 |
| Any article prefix after the same skip (Raw)  |     44,771 |        20,043 |                18,709 |           1,964 |          2,137 |
| Capital run alone                             |     49,897 |    **23,351** |                20,848 |               0 |          1,829 |
| Longer of Raw and capital run                 |     51,360 |        19,211 |            **24,953** |       **1,964** |      **2,719** |
| Longer of Lead and capital run                |     53,501 |        21,677 |                24,508 |           1,562 |          2,615 |
| Longer of Shared and capital run (SharedCase) | **53,599** |        21,230 |                24,872 |           1,859 |          2,639 |

**SharedCase recovered 70.83% versus 65.93% for capitalization.** It gained
6,516 and lost 2,814, with 4,002 pages improving and 1,633 worsening. Compared
with Raw plus case it gained 3,799 and lost 1,560. Most of that advantage comes
from avoiding overlong answers on one-word references. Raw plus case actually
led by 81 on clear longer ones. SharedCase also lost 2,121 singletons relative
to case alone. In
[Denis Diderot](https://en.wikipedia.org/w/index.php?oldid=1350576746), it took
`Jesuit college` and the editor linked only `Jesuit`.

Two controls help isolate the effect of position. Rotating the inferred lengths
among articles kept the starts but lost the association with the right edge.
Lead gained 11,836 and lost 2,793 against that rotation. Requiring both
immediate neighbors to vary across occurrences of a frequently joined span
gained 1,170 and lost 72 over the same frequency rule alone. Even so, both rules
finished below the simple article-prefix control without case.

**Position matters even at fixed spelling.** On different pages we paired a
one-word link and a longer link containing the identical anchor in the same
case. SharedCase recovered both labels in 1,124 of 2,474 pairs and Capital
in 926. Require the same Capital decision on both sides and Capital cannot get
both. Shared and Raw each got both in 352 of those 1,598 pairs.

**The gains depend on prior exposure.** Of the 38,423 clear longer labels,
36,994 occurred in training, 1,299 combined known words in a new way, 84
contained an unseen word, and 46 exceeded eight tokens. SharedCase and Capital
both scored 288 on new combinations and 43 with unseen words. Joining two pieces
on an interior word recovered 22 new combinations. For
[criticism of the WHO](https://en.wikipedia.org/w/index.php?oldid=1323092232),
`criticism of` began 23 inferred openings and `of the WHO` ended three. The full
four tokens never occurred together.

## Write from a prefix

Make a decision after **every alphabetic token** before looking up any link
position. Take the longest visible suffix D up to eight tokens found on at least
three training pages. Align its first use on each of up to 64 systematically
spaced pages. The 1,448,614 different suffixes supplied 48,771,635 training
positions. The 6,274 cuts without enough evidence count as misses.

- **Direct** chooses the most common next token, keeps only agreeing pages and
  repeats. **Whole** votes for the entire six-token continuation at once.
- **Lead** proposes the longest suffix X within D that starts an inferred
  opening. In each training occurrence look both ways for a complete opening
  around the anchor. Keep occurrences with the same left extent as X. Vote for
  the remaining words Y through their inferred right edge, including an
  immediate stop. With two or more votes for the winner, continue among those
  agreeing witnesses. Otherwise use Direct.
- **Words** reuses the proposed Y but admits every donor matching its literal
  tokens. **Multi** excludes one-token training intervals from the proposal
  vote. **Rotated** gives each training occurrence its neighbor's inferred
  boundaries inside the same set of witnesses. **Caps** uses capital runs for
  the intervals.

Only the training witnesses have visible futures. Count exact case-folded
continuations including punctuation. The next token can be End. Three and six
require that many real tokens ahead. The last column selects cuts
retrospectively at the first token of longer links.

| Vote    | Next of 1,749,533 | Three of 1,697,859 | Six of 1,619,861 | Next at 47,942 link starts |
| ------- | ----------------: | -----------------: | ---------------: | -------------------------: |
| Direct  |       **492,069** |         **81,807** |           34,196 |                 **20,423** |
| Whole   |           362,836 |             69,996 |       **35,450** |                     17,225 |
| Lead    |           478,555 |             80,365 |           34,021 |                     18,953 |
| Words   |           489,690 |             81,590 |           34,151 |                     20,395 |
| Multi   |           473,980 |             80,184 |           33,972 |                     20,314 |
| Rotated |           490,069 |             81,030 |           33,996 |                     20,258 |
| Caps    |           490,783 |             81,698 |           34,275 |                     19,363 |

**Insisting on an inferred boundary hurt the next token.** Lead gained 8,462 and
lost 21,976 against Direct, improving 2,248 pages and worsening 8,419. At longer
link starts it gained 447 and lost 1,917. With repeated rows and matching
nine-token prefixes excluded, Direct still won 419,153 to 406,133. Even when X
correctly located the left edge at a sampled word within a longer reference,
Direct won 14,682 to 14,015 on 34,029 cuts.

Lead supplied `Ireland` after
[places in Northern](https://en.wikipedia.org/w/index.php?oldid=1352818997),
where Direct proposed `District`. After
[in the event of a hung](https://en.wikipedia.org/w/index.php?oldid=1351830329),
Lead chose `jury`, displacing Direct’s correct `parliament`. Different plausible
Collections compete for the same visible words.

Knowing when to stop is a separate task. At random linked words, stopping
immediately gave the correct remaining words and length 45,905 times in 75,677.
Lead did so 50,938 times. Reading the inferred extent of Direct's selected
witness gave 51,115. At starts of longer links, Lead exactly finished 6,979 of
47,942 and Multi finished 9,377. Always taking just one token from Direct got
11,303. A single extra token was the right **length** on 28,585 available cuts.

## Return to the completed Collection

For 104,201 proposals of one to five words, join X to Y and try that Collection
as a new origin. Exclude all earlier donor pages. Score only if **every proposed
word and the token after it** match. Keep incorrect proposals in the
denominator.

- On 100,014 prompts with at least two fresh XY witnesses, aligning on XY gave
  **11,721** successes against **7,148** from its last word with equally many
  fresh pages. XY won 7,025 and lost 2,452. The original Direct vote got
  **18,750**.
- On 31,575 prompts where X shortened D and fresh pages also supported D
  followed by Y, keep equal numbers of witnesses for the two origins. The longer
  origin won **4,889 to 3,429**. The words preceding the proposed reference
  still matter.
- Even among 6,068 starts where the proposal exactly recovered the reference,
  fresh XY got 1,901 and its last word got 1,330. Direct got 2,825.

Could this change of origin ever do something the original positions could not?
On 42,401 eligible cuts the visible D plus the actual continuation through one
token beyond the proposal length was absent from training. **XY produced 689
exact new joins**, compared with 609 using the last word. These included 150
successes on 3,814 link starts. Only 174 of the 689 ended with an alphabetic
token. The 689 successes used 527 distinct proposed Collections and just 50
different final tokens. Counting the final tokens returned by
[the verifier](verify.py) gives 284 commas and 190 periods. This is limited
evidence of recombination. It includes formulaic text and punctuation.

An [independent check](verify.py) verified the fresh donor paragraphs and
confirmed that **all 584 distinct joined spellings** were absent from the
earlier articles. Each original D followed by Y did occur. We also replayed the
votes from reconstructed fresh page samples in 64 cases. Each new combination is
relative to this particular corpus and uses previously observed parts.

## Do readers want the same boundaries?

We gave [two AI readers](checks.md) the anchor and up to twelve tokens on either
side. Each chose both boundaries without seeing editor choices, program
decisions or each other's readings. On 80 clear, hash-selected references from
different pages, the readers agreed with each other in 76 cases. **Both chose
the editorial extent in 73**, including all 66 cases where the readers agreed
and neither flagged uncertainty. On 72 deliberately balanced disagreements
between Capital and SharedCase, both readers chose the editorial extent in 22 of
24 cases where only SharedCase matched, 14 of 24 where only Capital matched, and
20 of 24 where neither matched.

What happens when the same spelling appears elsewhere with no extracted link? We
copied 3,463 hypothetical extents to such occurrences on other pages. SharedCase
repeated the exact extent in both contexts for 1,717 pairs and Capital for
1,094. In a separate sample of 24 pairs, the two readers endorsed both extents
in just 13. This limits how far a link boundary can stand for a reader's
judgment in another passage. The [first](reader-a.tsv) and
[second](reader-b.tsv) readers come from the same model family, with possible
shared errors and prior familiarity with this prose.

[Check results](checked.txt) include the independent verification on development
then test, followed by the reading comparisons. Another audit checked 7,959
training occurrences, all 2,917 selected sites for 128 test prompts and their
Direct and Lead votes.

## Check or repeat the work

The [protocol](plan.md) records every rule, sampling detail and planned
comparison. [Development](development.txt) includes all trials used to choose
the main comparisons. [Test](test.txt) has the same tables. In the reading
tables, gains and losses compare with Capital unless a row names its comparison
after a slash. In writing, compare with Direct. In the final tables compare with
Phrase for the first five rules, then compare Long with Short. A page wins or
loses by its net change in correct answers. See [independent checks](checks.md)
for the subsequent verification and reader instructions.

We [froze the programs and development results](before.sha256) before preparing
any test prompt. We [froze the additional checks](checks.sha256) during the
training scan and [sealed all test decisions](predictions.sha256) before using
test references. Editorial judgments never supply training observations.

From the repository root, use Python 3.12 or later and a C++20 compiler named
`g++`. We used Python 3.14.11 and GCC 16.2 on Linux. Build the
[training introductions](../corpus/README.md),
[four article indices and lookups](../corpus/articles/README.md) and
[later prose, references and repetition flags](../corpus/links/README.md) first.
The experiment keeps its working files under `tmp/symbols/mentions/`. Allow 10
GiB beyond the corpora. The writer uses up to 64 pages per origin. Scans are
single-threaded. The test run took about 23 minutes for the predictions and five
for scoring and checks on this machine.

```bash
src=ai/training/mentions
work=tmp/symbols/mentions
sha256sum -c "$src/before.sha256" "$src/checks.sha256"
python3 -m unittest ai.training.mentions.test_mentions
if [ ! -f tmp/symbols/encyclopedia/index/positions ]; then
  python3 -m ai.training.completion.build_large encyclopedia
fi
python3 -m ai.training.mentions.prepare common
for split in dev test; do
  for phase in prepare scan origins edge sample cast recenter; do
    python3 -m ai.training.mentions.prepare "$phase" "$split"
  done
done
sha256sum -c "$src/predictions.sha256"
for split in dev test; do
  for stage in edges paired writing revisit audit; do
    python3 -m "ai.training.mentions.$stage" "$split"
  done > "$work/$split-all.txt"
  python3 -m ai.training.mentions.verify "$split"
done
cmp "$work/dev-all.txt" "$src/development.txt"
cmp "$work/test-all.txt" "$src/test.txt"
python3 -m ai.training.mentions.examples test
python3 -m ai.training.mentions.readers test
python3 -m ai.training.mentions.readers test --ratings "$src/reader-a.tsv" "$src/reader-b.tsv"
```

The final commands regenerate the windows and compare the original judgments.
Repeating the judgment task itself may give different answers. The tokenized
excerpts are adapted from English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Evaluation
links identify the exact revisions. Training examples link to the page IDs in
the [2023 release](../corpus/articles/README.md).
