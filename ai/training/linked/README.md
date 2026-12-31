# Which utterance conveys the same idea?

If two alternatives match every literal word of a prompt equally well, can their
other positions in English distinguish them?

Consider three test utterances from CK, shown with ordinary casing and spacing.
The originals and all other Tatoeba examples here are from the
[English export, CC BY 2.0 FR](../corpus/tatoeba.md).

- [Tom is going to agree.](https://tatoeba.org/en/sentences/show/6440318)
- [Tom will say yes.](https://tatoeba.org/en/sentences/show/2215723)
- [Tom must be homesick.](https://tatoeba.org/en/sentences/show/3436583)

Both candidates begin with `Tom` and put the period at the same position. No
other word matches. We looked only at where words and Collections had occurred
in **1,635,630 other English utterances**. That gave us an alignment of
`is going to` with `will`, and `agree` with `say yes`.

The English sentences in the first two links share translations in at least two
languages. The comparison had no access to those links, any translated words or
a dictionary. On **297 such choices** with controls for spelling, it picked the
linked alternative **230 times**, chose the other 63 times and tied four. A
separate reading of 100 of those questions found that the linked alternative
alone preserved the assertion on 79. The rule earned 61 first choices on those
79, allowing half credit for ties.

## From two columns to whole utterances

[Similarity from Symbols](../../symbols.md) suggests matching positions from
multiple origins and treating a Collection as a unit. We try the following way
to turn those observations into a decision.

1. Fold case, retaining punctuation. Treat each English utterance as one row
   with Start and End. For a word or contiguous Collection $X$, find all
   distinct pairs $C(X)$ of Masses just before and just after it, in the same
   observed row. Compare $X$ with $Y$ by $|C(X)\cap C(Y)| / |C(X)\cup C(Y)|$.
   Empty evidence earns zero.
2. Mark every occurrence of a word that also appears in the other utterance.
   Retain punctuation as fixed boundaries. Each remaining run of words can stand
   as a Collection or be divided into smaller ones. A piece cannot cross a fixed
   boundary.
3. Find the largest total agreement over ordered alignments of pieces. No word
   can be used twice. A match contributes its shared fraction multiplied by the
   smaller of the two lengths, measured in words. Skipped words contribute zero.
   The recursion either skips the final word on a side, or pairs two final
   pieces and asks the same question of the two shorter remainders.
   [The implementation](measure.py) keeps all totals as exact fractions.
4. Prefer the answer with greater total agreement. Every answer has the same
   number and placement of unmatched positions in each question. This score is
   designed for **these matched comparisons**. A sum on longer alternatives
   would have more opportunities to grow.

For the example above the two matches supply $533/10755 + 24/358 = 0.1166$ to
four decimal places. The other option supplied $646/86558 + 5/64 =
0.0856$, including a spurious alignment of `going to agree` with `homesick`.
Keeping the original rows lets us see how a plausible choice won.

**A highly specific overlap can be misleading.** Compare
[Tom is very ill](https://tatoeba.org/en/sentences/show/2273597) with
[Tom is awfully sick](https://tatoeba.org/en/sentences/show/5825663) and
[Tom is a sheriff](https://tatoeba.org/en/sentences/show/9999339), all by CK.
Comparing one word at a time chose the first alternative. Allowing Collections
reversed the decision. `very ill` and `a sheriff` shared just two of 22 distinct
contexts, but each match covered two words. The resulting $4/22$ beat
$79/8953 + 130/802$ for the two single words. See the witnesses after `became`
from [xtofu80](https://tatoeba.org/en/sentences/show/23599) and
[Amastan](https://tatoeba.org/en/sentences/show/8373502), and after `I'm` from
[Eccles17](https://tatoeba.org/en/sentences/show/6809333) and
[CK](https://tatoeba.org/en/sentences/show/11027362). A shared position cannot
decide which concept belongs there.

## What the choices test

We used the [component split](../corpus/tatoeba.md) and
[fixed the rules on development](design.md). The English links serve as
**references for evaluation**. For direct links, two English IDs were linked to
one another. For indirect links, the two English IDs had no direct link and
shared a translation ID in each of at least two languages.

Require changed words on both sides of a link. The 12,051 direct test links then
give 4,109 pairs in 3,072 components. The 9,719 indirect links give 8,536 in
4,027 components. This leaves out many insertions, deletions and changes in
order alone. Find a naturally written alternative in a different held-out
component. Require the same listed owner as the answer, length, punctuation,
positions of repeated words and **every position of every word shared with the
prompt**. Enforce this even for common words. No component participates twice
within a panel. The resulting questions are selective. Different panels can
reuse observations.

The filtered comparisons, called `clean` in the program, remove a major
shortcut. Exclude changed words containing an apostrophe. Exclude any changed
prompt word sharing its first two or last two letters with a changed word in
either answer. This still allows other spelling similarities.

| Panel             | Choices | Questions | Letters |  Words | Whole changed runs | Recursively divided | Spelling first, then divided |
| ----------------- | ------: | --------: | ------: | -----: | -----------------: | ------------------: | ---------------------------: |
| Direct            |       2 |       172 |  82.56% | 68.90% |             86.05% |              82.85% |                       84.30% |
| Direct filtered   |       2 |        51 |  56.86% | 67.65% |             77.45% |              71.57% |                       71.57% |
| Indirect          |       2 |       723 |  76.63% | 71.58% |             71.92% |              77.80% |                       78.63% |
| Indirect filtered |       2 |       297 |  56.73% | 73.91% |             76.26% |              78.11% |                       78.11% |
| Either            |      10 |       250 |  53.81% | 42.44% |             36.95% |              50.77% |                       52.77% |
| Either filtered   |      10 |        75 |  17.47% | 50.67% |             44.93% |              53.33% |                       53.33% |

Each entry gives a share of first place among ties. Letters aligns the residual
spellings in order. The last column gives priority to preserving the entire
shorter spelling. Neither uses language labels. On the filtered ten-choice
questions, the proposed division won outright **40 of 75** times, including 24
of 51 when multiple words changed on at least one side.

One-to-one changes cannot benefit from division. Of 137 filtered indirect
questions with a longer change, single words earned 96, whole intervals 103 and
division 108.5. Reversing the order of the proposed pieces, while keeping each
piece intact, reduced this to 102.5. With 23 filtered direct questions of this
kind the same three scores were 12, 17 and 14. The direct result was also less
stable across sources of evidence. There were just four filtered direct
questions involving no utterance from CK.

## What did the links mean?

Two agents working independently read a fixed sample with options in mixed
order. Each saw the prompt and the two English utterances, without method, ID,
owner or link. They judged each candidate on preserving the assertion, question
or instruction, including participants, polarity, time and quantity. A shared
topic alone was insufficient. They used the same underlying model and may share
errors. These are agent judgments.

| Panel               | Read | Linked alone | Both | Neither | Other alone | Disagreement | Division on linked alone |
| ------------------- | ---: | -----------: | ---: | ------: | ----------: | -----------: | -----------------------: |
| Direct filtered     |   50 |           48 |    0 |       2 |           0 |            0 |                  34.5/48 |
| Indirect filtered   |  100 |           79 |    1 |      19 |           1 |            0 |                    61/79 |
| Additional direct   |   25 |           24 |    0 |       0 |           0 |            1 |                    23/24 |
| Additional indirect |   25 |           18 |    0 |       7 |           0 |            0 |                    12/18 |

For example the readers both rejected the change from
[siblings](https://tatoeba.org/en/sentences/show/69564) to
[brothers](https://tatoeba.org/en/sentences/show/237900), despite the
translation evidence, both by CK. Agreement with the links and preserving
Meaning are distinct tests. [Recreate the displays](readers.py) and
[inspect both judgments](ratings.tsv).

## Can we repeat the process?

We also let two words serve as common origins if they were each other's
strongest positional match in one half of training. These provisional links
included both `mad` with `angry` and `cold` with `hot`. The positions gained in
the other half by this step alone recovered about 60% of the filtered indirect
links. Adding them to literal evidence brought **no consistent improvement**.
The [reciprocal results and controls](controls.md) cover the split, direction,
name and spelling clues, repeated substitutions, sampling and near copies.

## Can we write the other utterance?

The [changed-beginning experiment](continuation/README.md) gives the system the
**first two words** of a second utterance, with no list of possible endings. It
recovered 668 of 1,407 indirect continuations in fresh components. Where every
continuation needed a word absent from the input it recovered 72 of 602. The
report follows the words it supplied, including a paired test in which changing
the first utterance led to different completions of the very same beginning.

## Reproduce

Use Python 3.12 or newer from the repository root and first prepare the
[fixed English export](../corpus/tatoeba.md). The largest measured process used
about 2.2 GiB. The printed test tables use seed 0. Later seeds check other draws
from the same pool. Files of ID tuples and measurements stay in
`tmp/symbols/linked/`.

```sh
python3 -m unittest ai.training.linked.test_run
sha256sum -c ai/training/linked/freeze.sha256
python3 -m ai.training.linked.questions dev
python3 -m ai.training.linked.run dev
python3 -m ai.training.linked.questions test 0 1 2 3 4
python3 -m ai.training.linked.run test 0 1 2 3 4
python3 -m ai.training.linked.run test --screen
python3 -m ai.training.linked.reciprocal test 0
python3 -m ai.training.linked.reciprocal test 1
python3 -m ai.training.linked.audit test
python3 -m ai.training.linked.audit test 0 1 2 3 4
python3 -m ai.training.linked.readers --score
python3 -m ai.training.linked.trace --ids 6440318,2215723,3436583 2273597,5825663,9999339
```

The trace command also takes text. Keep the literal matches fixed and supply
each alternative as a separate argument.

```sh
python3 -m ai.training.linked.trace 'A visitor returned.' 'A visitor came back.' 'A visitor fell asleep.'
```
