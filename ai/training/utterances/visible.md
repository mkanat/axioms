# When the next word confirms a learned change

An additional true word can disqualify the very row that predicted it.

[CK's 6230951](https://tatoeba.org/en/sentences/show/6230951) reads
`Tom still has the car his father gave him three years ago.` Given
`Mary still has the car`, the [one-change rule](README.md) finds this row.
Changing `Tom` to `Mary` went with `his` → `her` in 2,698 of 2,722 positions and
`him` → `her` in 927 of 929. The projected ending,
`her father gave her three years ago.`, recovers
[CF's 6408604](https://tatoeba.org/en/sentences/show/6408604). These examples
and adaptations are
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

Now reveal the first word of that ending.

```text
Tom  still has the car his | father gave him three years ago.
Mary still has the car her |
```

No training opening differs in just one position. But these two differences are
precisely the ones that moved together in the earlier examples. Align on that
joint change and the rest of the earlier row becomes available again. The latest
change, `his` → `her`, went with `him` → `her` in 21 of 23 observations. This
restores the exact ending.

```sh
python3 -m ai.training.utterances.growth --prompt "Mary still has the car her"
```

## Test the alignment

This exploratory follow-up began after the [different cut lengths](controls.md)
revealed a steep drop in the supply of sources. We used the six-word development
cut to choose how to continue after a second exchange, then applied those
procedures to the six- and seven-word test panels. The panels can contain the
same underlying utterances.

Find training openings differing at exactly two visible positions. Let the
changes in reading order be `x` → `y` and `u` → `v`. For duplicate openings use
the earliest training row.

- **First** ranks the opening by support for the first exchange.
- **Separate** takes the support for each exchange as if it occurred alone. Rank
  by the smaller support, then the larger.
- **Joint** requires a repeated forward majority for `u` → `v` with `x` → `y` in
  the same observed pairs. Rank by that vote count, then support for the first
  exchange.

Resolve remaining ties by earliest source. Continue by looking first for a
decision from the latest change, then the second visible change, then the first.
As each new word changes, it becomes the latest origin. We also tried copying
and keeping only the first or only the second origin. The rule with updated
origins gave 3,785 exact completions among 15,330 development cases with joint
evidence. The corresponding figures were 3,590 copied, 3,768 from the first
origin and 3,727 from the second.

Hold the prompt set fixed to the cases with **joint evidence**. Every entry
counts exact entire endings including punctuation.

| Opening rule                               | 6 words, 15,399 prompts | 7 words, 8,418 prompts |
| ------------------------------------------ | ----------------------: | ---------------------: |
| Original single difference where available |                   3,013 |                  1,987 |
| Two differences ranked by First            |                   2,468 |                  2,252 |
| Separate                                   |                   3,392 |                  2,661 |
| Joint, copy the rest                       |                   3,599 |                  2,734 |
| Joint, first origin only                   |                   3,774 |                  2,835 |
| Joint, second origin only                  |                   3,730 |                  2,841 |
| Joint, update origins                      |                   3,796 |                  2,860 |

How much came from ranking the candidates after requiring joint evidence?
Restrict **every rule to the identical set of jointly supported openings** and
update origins for all. At six words, choosing the earliest row gave 3,424,
First 3,792, Separate 3,734 and Joint 3,796. At seven words the counts were
2,668, 2,859, 2,842 and 2,860. Once openings qualify, ranking by the first
exchange alone does almost as well as ranking by their joint count.

At six visible words, 1,794 of these prompts had no original source. Joint
recovered 703 and Separate recovered 640 there. At seven the counts were 800 and
749 on 1,614 prompts. Most of these **complete** matches are reuse of an
observed ending. Of 1,547 six-word cases with a normalized reference ending
absent from all training text, Joint recovered 21. At seven words the count was
11 of 503.

## How many questions can it answer?

Apply the following priorities to **all** prompts. The first available source
supplies the answer. The original one-change rule uses its forward projection.
The two-change rules update origins.

| Priority                        | 6 words answered | Exact of 72,121 | 7 words answered | Exact of 52,170 |
| ------------------------------- | ---------------: | --------------: | ---------------: | --------------: |
| Single                          |           36,201 |           8,157 |           19,119 |           5,813 |
| Single then Joint               |           37,995 |           8,860 |           20,733 |           6,613 |
| Joint then Single               |           37,995 |           8,940 |           20,733 |           6,686 |
| Single then Separate            |           56,862 |          10,012 |           30,787 |           7,616 |
| Joint then Single then Separate |           56,862 |          10,155 |           30,787 |           7,740 |

Most of the extra successes come from allowing a second position at all. Giving
Joint priority at six words added 3,251 complete matches and lost 1,253 relative
to Single alone. Keeping Single whenever available and adding Separate gave
1,855 extra matches with no losses. Next word counts for Single, then that
conservative extension, then the full combined rule were 13,639, 17,352 and
17,680. At seven words they were 8,693, 11,537 and 11,832.

Several checks qualify this result.

- Among prompts and references with neither exact word `Tom` nor `Mary`, the
  combined rule raised recovery from 4,559 to 6,001 of 52,788 at six words, and
  from 2,648 to 3,716 of 36,197 at seven.
- Remove all CK training rows and test only CK-owned questions. At six words the
  combined rule raised recovery from 1,301 to 2,289 of 26,013. At seven the
  change was 697 to 1,618 of 19,403.
- Among cases with joint evidence, require the prompt's component to be absent
  from all shorter scored panels starting at width four. Joint matched 469 of
  3,491 at six and 215 of 1,261 at seven. The shorter panels had already used
  many of the easier cases.

## Can we simply keep the previous prediction?

For the **same** held-out utterance at two adjacent cuts, save the initial
projected ending. If the next revealed word agrees with its first word, keep the
remainder provided at least one other word remains. Otherwise apply the
single-difference rule to the longer prompt. For controls, keep the remainder
whenever long enough or require agreement only with the earlier unmodified
source.

| Choice                                       | From 5 to 6, 64,394 prompts | From 6 to 7, 48,539 prompts |
| -------------------------------------------- | --------------------------: | --------------------------: |
| Start again at the longer prompt             |                       7,131 |                       5,236 |
| Keep the rest whenever long enough           |                       5,806 |                       4,660 |
| Require agreement with the unmodified source |                       7,141 |                       5,244 |
| Require agreement with the projection        |                       7,335 |                       5,382 |

Every earlier exact prediction necessarily agrees with the revealed word.
Requiring agreement thus rescued all 244 previously correct endings that
starting over lost at the first transition. It spoiled 40 answers that starting
over would get right. At the second transition the figures were 170 and 24. This
costs an extra prediction from the shorter opening.

Joint alignment can recover much of this information without remembering the
earlier answer. Of the 244 lost endings, it restored 212, using the same source
in 203 cases. Of the 170, it restored 148, using the same source in 134 cases.

## Reproduction

After the [main study](README.md#reproduce-the-counts), including its two sets
of training observations, run the following. The growth command also needs the
existing four-word test file.

```sh
python3 -m ai.training.utterances.study dev --width 6
python3 -m ai.training.utterances.visible dev --width 6
python3 -m ai.training.utterances.study test --width 5
for width in 6 7; do
  python3 -m ai.training.utterances.study test --width "$width"
  python3 -m ai.training.utterances.visible test --width "$width"
  python3 -m ai.training.utterances.study test --width "$width" --without-ck
  python3 -m ai.training.utterances.visible test --width "$width" --without-ck
done
python3 -m ai.training.utterances.growth
```
