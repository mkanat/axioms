# After the first error

The [exact restart comparison](restart.md) can stop reading an attempt on its
first miss. Here [the writer](live.cpp) actually goes on using whatever it has
written. We used the ASV source and BSB training partner and ran to End from
every empty opening and every available six-position opening. The
[descriptive plan](rolling_plan.md) followed the exact comparisons and a small
implementation check. It was recorded before running all test rows.

**Every run reached End.** Realigning produced shorter continuations on average.
Starting from nothing, Strong wrote 27.64 positions per passage on average. On
the same sources the writer that realigned after each position wrote 21.48.
Waiting until a proposed Collection was finished raised that to 21.82. The
reference had 25.82. Length alone cannot distinguish an omission from a concise
restatement.

| Held-out opening | Method | Requests | Whole exact | Identical to Strong | Positions written | Shorter than reference | Longer |
| ---------------- | ------ | -------: | ----------: | ------------------: | ----------------: | ---------------------: | -----: |
| Empty            | Strong |    4,480 |          15 |               4,480 |           123,814 |                  1,196 |  2,770 |
| Empty            | Each   |    4,480 |          14 |               2,419 |            96,240 |                  2,513 |  1,582 |
| Empty            | Units  |    4,480 |          14 |               2,488 |            97,772 |                  2,463 |  1,630 |
| Six              | Strong |    4,466 |         102 |               4,466 |            86,384 |                  1,741 |  2,091 |
| Six              | Each   |    4,466 |         100 |               2,801 |            68,258 |                  2,611 |  1,357 |
| Six              | Units  |    4,466 |         101 |               2,848 |            68,832 |                  2,582 |  1,379 |

Lengths exclude End. Exact recovery includes it. The second group includes short
endings and even openings where only End remains, which explains its higher
exact totals than the earlier comparison requiring six remaining positions. All
directly generated exact outcomes agreed with the adjacent request calculation,
including the six-position comparison wherever applicable.
[Development counts](results/dev-rolling.txt) show a similar shortening to the
[test counts](results/test-rolling.txt).

## One omission and one repetition

In development, Proverbs 7:24 has
`hearken unto me , and attend to the words of my mouth` in the source. From
`now , my sons , listen`, Strong used `unto` at source position 7 to propose
`to`. This gave the exact continuation
`to me , and attend to the words of my mouth .`. Starting again on the same `to`
moved the alignment to the later identical word at position 12. Both restarting
methods then gave `to the words of my mouth .`. The shorter sentence reads
naturally and drops part of the source.

We looked for a final run of at least three adjacent copies of one Collection
spanning at least twelve new positions. One held-out row produced such a run,
under both restarting methods and both opening lengths. The same check found
none in Strong or the references, and none on development. Shorter repeats and
repetitions elsewhere in a passage are outside this measure.

In Zechariah 12:12 the source mentions the houses of David and Nathan. Strong
kept both names. From Start, Each and Units produced this text.

> the land will mourn , each clan apart , and their wives apart , and their
> wives apart , and their wives apart , and their wives apart ,

The source contains two mentions of wives. The writer has repeated five
positions four times. The [trace](results/repetition.tsv) explains why it
eventually stopped. Source coordinates count from zero.

| Positions written | Newest Mass | Source position just after the rightmost match |
| ----------------: | ----------- | ---------------------------------------------: |
|                 8 | `apart`     |                                              9 |
|                 9 | `,`         |                                             19 |
|                13 | `apart`     |                                             23 |
|                14 | `,`         |                                             33 |
|                18 | `apart`     |                                             23 |
|                19 | `,`         |                                             33 |
|                23 | `apart`     |                                             23 |
|                24 | `,`         |                                             33 |
|                28 | `apart`     |                                             37 |

The two forward jumps skip the names at 16 and 30. Twice the new `apart` takes
the writer back to 23. At length 28 the longer prefix selects the last `apart`
instead. That leaves the last separator and End. A repeated local sequence can
therefore accompany changing origins in the whole passage. The absence of
unfinished runs in this sample supplies no general guarantee of termination
without the length limit.

## Reproduction

From the repository root, after the [other inputs](README.md) are ready, run the
following. Omit `--write` to check an existing output. The reference is joined
after writing. The per-step illustration feeds prefixes of the writer's **own**
text back to the query checker.

```sh
d=ai/training/editions/write/checks
x=tmp/symbols/editions/write/checks
sha256sum -c "$d/rolling.sha256"
python3 -m ai.training.editions.write.checks.rolling dev --write
python3 -m ai.training.editions.write.checks.rolling test --write
g++ -std=c++20 -O3 "$d/anchors.cpp" -o "$x/anchors"
python3 - <<'PY' | "$x/anchors" "$x/../asv-bsb/train"
from ai.training.editions.write.checks.rolling import HERE
i = 2967
source = (HERE / "test.requests").read_text().splitlines()[i]
sentence = (HERE / "test.tsv").read_text().splitlines()[i + 1].split("\t")[6]
words = sentence.split()
for q in range(0, len(words), 2):
    print(source + " ".join(words[:q]))
PY
```

The checker shows two consecutive decisions per input. In the count files `same`
counts identical endings to Strong. `limit` counts runs halted without End.
`repeat` counts the final repetitions, `added` restricts them to a sequence
absent from both the full source and the reference, and `both` counts a
repetition at the limit on a run without End.
