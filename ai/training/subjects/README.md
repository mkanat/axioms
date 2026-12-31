# Use a visible name to find the answer

> Yosemite National Park is in the US state of **California**\
> Zion National Park is in the US state of **Utah**

The same five words precede both answers. Neither whole sentence occurred in
training. In the first example row 6,969,725 places Yosemite National Park in
California. Another row, 170,142, gives `in the US state of California`.
Changing the subject sends us to rows 6,211,649 and 890,895 instead. This makes
the two constraints observable separately.

Here is the failure of the same rule.

> The state capital of Oregon is the city of **Washington**

The Oregon article mentions a shared boundary with Washington. A different
article supplies `is the city of Washington`. The two positions are real. The
relation is wrong. The [experiment on changes of order](../facts/README.md)
looks for a more specific relationship when the same request recurs.

## Move the origin twice

The [description experiment](../definitions/README.md) assumed that the wanted
answer was the heading of an article whose introduction resembles the prompt.
Here the prompt may supply the heading. The [paper](../../symbols.md) suggests
using Mass, aligning on a Collection and asking where another Collection has
been observed relative to it. We make the following choices.

1. **Keep both forms.** In the training introductions count how often each
   folded spelling starts with an uppercase or lowercase letter away from Start.
   Ignore words immediately after `.`, `!` or `?`. Call it usually capitalized
   if uppercase wins.
2. **Find a visible subject.** Try the one-to-four-token title Collections in
   the prompt that contain any of the four distinctive origins from the
   description experiment. Prefer more capitalized words that are usually
   capitalized, then more capitalized words, ignoring the very first one unless
   usually capitalized. Break ties by shorter title, rarer shared origin and
   earlier position. Prefer an exact case match among headings.
3. **Move to that introduction.** From the first 160 positions take all
   intervals that are also short titles and absent from the prompt. Require the
   interval to start with a capital and contain at least one usually capitalized
   Mass.
4. **Return to the requested position.** Ask how many of the final prompt
   Masses, up to six, have appeared consecutively before the whole candidate
   anywhere in training. Maximize this length, then take the earliest interval
   in the subject's introduction, then the widest one.
5. Use this result if we counted at least one capital in the subject and
   witnessed at least two final Masses before the candidate. Otherwise use the
   original description rule (`combined`).

There is no set of relation words, proper names supplied by a reader, or answer
length given per prompt. Both rules do use supplied article titles. This is a
short factual continuation task with one exact folded reference per prompt.
Alternatives like `eggshell` for `shell` can lose credit.

## A new test of the change

We used the first three factual panels, including the previous experiment's
test, as **development** here. We explored three versions of subject choice,
including the treatment of the first capital and case collisions. We compared
eight priorities, three subject requirements and four minimum lengths on these
220 prompts. Two and three final Masses tied for the best combined count on
Structured. We chose two. The final rule changed 45/220 to 65/220 in 2026 (25
gains, 5 losses) and 24/220 to 44/220 in 2023.

Two other agents wrote [100 named prompts](atlas.tsv) and
[60 ordinary descriptions](plain.tsv). The former have
[external reference sources](sources.tsv). The latter ask about things such as
everyday tools, animals, food, weather and books. Each pair changes the answer
while retaining the final three tokens. No test prompt or reference repeats
development. Neither author's key was given to the predictor. We recorded
digests before opening the answers and reran the code after cleanup to confirm
identical results.

| Exact first answers                 | 2023 named /100 | 2026 named /100 | 2023 ordinary /60 | 2026 ordinary /60 |
| ----------------------------------- | --------------: | --------------: | ----------------: | ----------------: |
| Unrestricted continuation           |               3 |               5 |                 1 |                 0 |
| Original description rule           |               3 |               3 |                 4 |                 7 |
| Use a visible subject when eligible |              10 |              17 |                 4 |                 7 |

The ordinary prompts never triggered a change in either snapshot. On named
subjects in 2026 there were 73 activations and 72 different predictions from the
original rule. They gained 17 answers and lost **all three** previous hits. Of
20 questions in each group, first answers matched 9 geography, 2 history, 4
arts, 1 science or technology and 1 other. The program got both sides of 5
pairs, repeated itself on 9 and never returned the other side's answer. Free
continuation got one pair and repeated itself on 27. As before, a free
continuation earns credit for starting with the full answer, even with extra
text.

### Which part helped?

Change the choice of interval **on the same activated prompts**. Keep the
fallback fixed on all others. The backward control keeps the answer intact, then
looks for the prompt's final positions running away from it in reverse.

| Priority on the named prompts                    | 2023 first /100 | 2026 first /100 | 2026 both /50 |
| ------------------------------------------------ | --------------: | --------------: | ------------: |
| Longest forward placement, earliest, then widest |              10 |              17 |             5 |
| Backward placement                               |               8 |               5 |             1 |
| First name                                       |               9 |              11 |             3 |
| Widest name                                      |               6 |               7 |             0 |
| Most frequent                                    |               4 |               1 |             0 |
| Forward, breaking ties by frequency first        |               7 |               8 |             1 |
| Forward, allow any capitalized start             |               9 |              19 |             6 |
| Forward, allow any title                         |               7 |              10 |             4 |

The less restrictive case rule wins two additional answers in 2026 and loses one
in 2023. We retained the original rule. In a further control, use any title even
without a counted capital in the subject if its own winning length is at least
two. Subject selection still uses case. That gave 4 and 10 named hits
respectively.

### Where do the answers disappear?

These counts audit the reference only **after** construction. The first four are
independent availability checks. The remaining rows follow the stages of the
subject rule.

| Evidence on 100 named prompts                 | 2023 | 2026 |
| --------------------------------------------- | ---: | ---: |
| Answer in any introduction                    |   98 |   99 |
| Eligible spelling in the title inventory      |   84 |   93 |
| Answer after final two prompt Masses anywhere |   68 |   72 |
| Full prompt plus answer                       |    0 |    0 |
| Subject with a counted capital                |   99 |  100 |
| Its opening 160 positions contain answer      |   32 |   53 |
| Can propose that interval as a title          |   26 |   51 |
| Starts with a capital                         |   21 |   45 |
| Contains a usually capitalized Mass           |   17 |   39 |
| Can follow at least two final positions       |   14 |   30 |
| Chosen by subject rule                        |    7 |   17 |

Three additional 2023 hits came from the fallback. All 24 successful activations
needed the strongest placement evidence from **outside** the chosen article,
even when searching the full lead. Three 2026 hits had a shorter two-position
match inside its first 160. For 15 of 17 hits in 2026, the final three Masses
plus answer occurred somewhere in training. The test is largely about choosing
among familiar endings. The two snapshots
[share most of their page IDs](../corpus/README.md).

### Which answers did the source support?

Two more AI readers saw all 126 activated cases in shuffled order, without the
reference answers or method. For each of the 24 exact hits we also kept its
chosen heading, article and answer fixed and supplied the other prompt in the
pair. We asked about the evidence for the proposed completion in the first 160
positions of that article. The readers [agreed on 149 of 150](ratings.tsv). We
use the lower reading.

| Activations                         | Direct statement or clear paraphrase | Indirect evidence | Unsupported |
| ----------------------------------- | -----------------------------------: | ----------------: | ----------: |
| 2023 exact hits                     |                                    6 |                 1 |           0 |
| 2026 exact hits                     |                                   11 |                 6 |           0 |
| 2023 misses                         |                                    4 |                 5 |          37 |
| 2026 misses                         |                                    7 |                 2 |          47 |
| Same articles with the other prompt |                                    0 |                 0 |          24 |

Both readers marked the Halifax reference as indirect. A place name in an
article does not establish which city is the capital. Conversely, a supported
continuation can end before a full answer. The 2026 misses include `Leonardo`
for `Leonardo da Vinci`, `Nathaniel` for `Nathaniel Hawthorne` and `Canis` for
`Canis Major`. Another source of disagreement is an ambiguous question. Toronto
is the intended city of the CN Tower, but the 2023 article on the Edmonton tower
directly supported Edmonton. All these cases retain the original exact scores.

## Reproduce

Prepare the [two Wikipedia corpora](../corpus/README.md) and their
[position indexes](../completion/README.md). The additional `interior` files are
four bytes per folded spelling. The single-prompt command defaults to Structured
and prints training row and token numbers starting at zero.

```sh
for source in encyclopedia structured
do
  python3 -m ai.training.subjects.case "$source"
  python3 -m ai.training.subjects.study "$source" atlas plain dev
  python3 -m ai.training.subjects.audit "$source"
done
python3 -m ai.training.subjects.report
python3 -m ai.training.subjects.evidence --prepare
python3 -m ai.training.subjects.evidence
python3 -m ai.training.subjects.ask 'Yosemite National Park is in the US state of' 'Zion National Park is in the US state of' 'The state capital of Oregon is the city of'
python3 -m unittest ai.training.subjects.test_run
```

The label-free prediction files under `tmp/symbols/subjects/` reproduced these
SHA-256 digests. The original masked runs used a separate copy of each prompt
file with its final field withheld.

```text
5be6c8da18376e2921aa7870c692b7c29dad3bf67535b621be01897b059d31b9  encyclopedia-atlas.tsv
d7718c6ddad608ac70e08bb8aab12249cf7013b91fdc8608f96c44a6d48df01b  encyclopedia-plain.tsv
88bc91ca2a28045b301e09c3684f465f0e2b4ddad3c701e6625ce6599d4d956d  structured-atlas.tsv
b5bf9150b5a6e173fb8654ed0c037222e52260515dc1a9fd35e1ceba475d5883  structured-plain.tsv
```
