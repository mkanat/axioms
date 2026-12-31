# How a word can move the wrong distance

Try this invented passage after [preparing training](../run.md).

```sh
m=ai.training.revisions.movement.neighbor
python3 -m "$m.issue" ask 'Elisa is a former United States champion .'
python3 -m "$m.issue" words 'United unusual university hour one historic MRI'
python3 -m "$m.construct" 'Elisa is a former United States champion.'
```

The last command reads the training openings once. It displays alternatives even
when changing the original would be unwise. These are worked examples from
training. They carry no evidence of what an editor would do with this invented
sentence.

## Moving a word changes its neighbor

Among the recurring movements that change one word immediately before a
crossing, the most widespread change takes `a` into `an`. It often occurs when
`former` moves. The program can also see `former` moving without a change of
preceding word.

In 3,886 training movements a single initially capitalized ASCII word passed
`former` at this site. The preceding word became `an` in 2,702 of them. The
specific partner `American` occurred 2,085 times. The partner `United` occurred
zero times. Following the majority leads to

```text
Elisa is an United former States champion .
```

Now give `United` position zero. Other pages have evidence for both
possibilities immediately before it. Among the independent old openings, 16,069
pages exhibit `a` in that column and 11 exhibit `an`. These counts fold case on
`United` and require the literal preceding spelling. A single page can exhibit
both. The result becomes

```text
Elisa is a United former States champion .
```

The new origin supplies a better choice of article. The name remains broken.

## Move the whole Collection

Change the origin again, this time to the chosen `a`. In 14,828 places
`United States` starts immediately after `a` in the independent training
openings. There are 16,315 instances of `United` at +1 and 14,969 instances of
`States` at +2. Each word occurs in its proposed column overwhelmingly with the
other. The next pair, `States champion`, never appears in the corresponding
columns +2 and +3. Use both words as Y. This gives

```text
Elisa is a United States former champion .
```

A run of initial capital letters yields the same boundary in this example. The
adjacent pair is strong even without an article. It occurs 333,737 times against
individual counts of 417,127 and 341,182. Those simpler controls matter.
Preserving `United States` still leaves the question of which assertion this
word order expresses, and whether to move at all.

## Could the spelling alone suggest the new neighbor?

Remove the exact spelling's own vote. Group other folded spellings by successive
initial letters. Each votes once for the article observed on more of its
training pages. Use the longest beginning up to four letters with at least three
other voters and a strict majority.

| Word       | Direct pages `a` / `an` | Beginning | Other spellings voting `a` / `an` | One letter | Longer beginning |
| ---------- | ----------------------: | --------- | --------------------------------: | ---------- | ---------------- |
| United     |             16,069 / 11 | unit      |                            21 / 1 | an         | a                |
| unusual    |               1 / 1,163 | unus      |                             0 / 6 | an         | an               |
| university |               2,696 / 3 | univ      |                            36 / 0 | an         | a                |
| hour       |                 1 / 664 | hour      |                            0 / 13 | a          | an               |
| one        |                 771 / 2 | one       |                           299 / 9 | an         | a                |
| historic   |          38,051 / 3,844 | hist      |                            70 / 1 | a          | a                |
| MRI        |                  0 / 20 | mri       |                             3 / 0 | a          | a                |

The repeated positions separate `United` and `unusual` despite their common
first two letters. The spelling check fails for `MRI`. Both alternatives have
many actual occurrences before `historic`. A majority is evidence of use in
these openings, with no prohibition against an alternative use. No sound,
syllable, pronunciation or exception list is supplied to the program.
