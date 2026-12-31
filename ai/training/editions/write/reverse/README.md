# Would we get the original wording back?

**A reversible substitution can change the assertion.** Asked to give current
wording for a trip across "the river", the [earlier writer](../readings.md)
supplied "the Nile". Three of nine matching positions favored this change.
Starting over in the proposed version recovered "river" by 15 of 26 votes. Both
masked readers accepted the English and register. Both rejected preservation of
what the original said. We supplied no evidence for the identity of the river.

Here we test the same idea on all 134,400 complete drafts from Start on the
[held-out books](../../../corpus/editions/README.md). Given a proposed exchange
of X for Y, line up the training observations the other way around. From Y, does
the resulting vote choose to consume exactly Y and write exactly X? The
[checker](recover.cpp) can verify that itself. **Full** consults the draft
beginning at Y and the original text preceding X. The earlier words of the
original are available. It gets no reference version to compare with and no X to
match when deciding the reverse vote.

This was an exploratory follow-up after the unprompted results. The
[plan](plan.md) fixed the reverse checks and comparisons before we used them on
test. We keep accepted changes and return all others to their original wording,
without further revisions. Other changes were proposed in the presence of words
that might now be missing. The [repeat study](../repeat/) separately tests what
happens when the next choice actually starts from the revised wording.

## Hold the amount of change constant

Per passage we require the same number of changes for each combination of
original length, new length, lexical counts on both sides and number of new
lexical occurrences. Each comparison in this table therefore keeps exactly
302,379 changes out of 554,348 and introduces exactly 274,212 occurrences of
words absent from their respective sources. The number to retain in each group
comes from Full in every method, including Share and Hash. This compares
**which** proposals to keep given those quotas.

- **Share** prefers a proposal supported by the greatest fraction of eligible
  forward votes. **Depth** prefers decisions agreeing in more columns.
  **Support** prefers more votes for the winning proposal. **Hash** orders
  proposals by a digest of address and position.
- The three other checks use Share within equal reverse decisions. **Alone**
  looks for Y alone in the reverse table. **Draft** uses earlier words from the
  draft. **Left** allows the preceding original words but withholds positions
  beyond Y in the draft.

"Recovered" counts newly supplied occurrences that also appear somewhere in the
real target, matching repetitions one to one without checking order. Wins and
losses count passages where **Full** recovers more or fewer than the method on
that row. The other two columns count exact matches of the first six positions
or of the entire passage when it differs from the source. The corresponding
denominators are 134,250 and 133,308.

| Which changes to keep | Recovered | Unequal outputs | Full wins | Full losses |    Six | Entire and changed |
| --------------------- | --------: | --------------: | --------: | ----------: | -----: | -----------------: |
| Full                  |   146,943 |               0 |         0 |           0 | 17,659 |                525 |
| Share                 |   150,497 |          24,529 |     3,371 |       6,720 | 17,739 |                530 |
| Depth                 |   149,109 |          23,154 |     3,799 |       5,861 | 17,777 |                528 |
| Support               |   146,265 |          30,203 |     6,548 |       5,921 | 17,370 |                528 |
| Hash                  |   144,675 |          31,858 |     7,786 |       5,729 | 17,170 |                521 |
| Alone first           |   148,070 |          12,398 |     1,668 |       2,743 | 17,670 |                526 |
| Draft first           |   147,347 |           4,608 |       646 |       1,047 | 17,677 |                524 |
| Left first            |   147,552 |           4,870 |       570 |       1,175 | 17,684 |                525 |

Full beat Hash on recovered occurrences in 29 directions. Share beat Full in 29.
Many groups have only one permissible choice, and a matched quota can leave
little room for differences. The [whole results](results/test.whole.tsv) also
include each check operating with its own number of changes.

The benchmark without any checking supplied 449,647 new occurrences and
recovered 219,752 of the 1,007,327 occurrences required by the references.
Reducing the number of changes raised the fraction right but also reduced
coverage. Full matched 1,431 whole passages, down from 1,603. Of those, only 525
differed from the source, down from 951. For a reference requiring at least two
distinct new spellings, Full recovered 206 entire passages against 419
originally and 206 for Share. Whole matches that allow copying can hide some of
this loss.

## Locate each proposal

Find the two positions on either side of X and require that each such flank be
unique in the source and in the reference. The intervening reference wording can
agree with the proposal Y, preserve X or give neither. This selects relatively
similar passages. In the table every proposal **adds a new lexical Mass**. An
accepted and a rejected proposal are both attempts to change the original.

| Full decision | Proposed | Locatable | Reference has Y | Reference keeps X |
| ------------- | -------: | --------: | --------------: | ----------------: |
| Accept        |  240,086 |    34,492 |          19,727 |             5,261 |
| Reject        |  142,066 |    16,518 |           6,337 |             2,415 |

This gives 57.2% against 38.4% among the locatable proposals. We can also
compare one accepted and one rejected proposal from the same direction, matching
without replacement and discarding unmatched cases. "Votes" holds constant the
two vote counts, column depth and the change properties used above. "Exchange"
holds constant X and Y themselves. Either label can describe substantially
different positions.

| Matched by | Pairs | Only accepted Y right | Only rejected Y right | X right on accepted side | X right on rejected side | Directions up / down |
| ---------- | ----: | --------------------: | --------------------: | -----------------------: | -----------------------: | -------------------: |
| Votes      | 3,797 |                   886 |                   660 |                      627 |                      761 |               24 / 5 |
| Exchange   | 3,790 |                   929 |                   481 |                      382 |                      534 |               29 / 0 |
| Both       |   612 |                    90 |                    90 |                       53 |                       78 |              12 / 15 |

In the last row each side was correct on 370 proposals, with 280 pairs right on
both sides. Thus reversibility distinguished better and worse locations for
identical changes in the broader sample. The extra gain disappeared in the
smaller sample also matched on forward evidence. These are different
populations. The stricter check has little information about unusual
substitutions. See the [local](results/test.local.tsv) and
[matched](results/test.paired.tsv) counts by direction.

## Masked reading

The [additional reading](reading.py) took 64 clear, distinct passage addresses
apiece from six directions. Full and Share must both supply at least two
distinct new lexical spellings, with different sets of occurrences. This
excludes unchanged outputs, including cases where those writers happen to agree.
It also excludes passages from the [previous readings](../readings.md). The 384
retained cases are a sample **in dispute**.

Each of 128 fresh AI sessions considered 24 displays. Two readers judged each
display separately with the [same rubric](../rubric.md). We required both to
approve each reported criterion. "Both" requires English flow and preservation
of the assertion. "All" also requires the register. This uses the
[recorded judgments](ballots.tsv). These sessions may share errors and recognize
a familiar passage.

| Rendering                      | Flow | Assertion | Both | Register | All |
| ------------------------------ | ---: | --------: | ---: | -------: | --: |
| Full                           |  230 |       226 |  165 |      231 |  94 |
| Share                          |  222 |       219 |  156 |      239 |  90 |
| Original writer, all proposals |  166 |       158 |  105 |      307 |  82 |
| Reference                      |  365 |       212 |  204 |      379 | 199 |

On the planned comparison of flow and assertion, Full gained 47 against Share
and lost 38, with three directions up, one down and two tied. For all three
criteria the gains and losses were 36 and 32. Against the unfiltered writer Full
gained 69 and lost nine on the first two criteria, while yielding much less of
the requested register. None of the writers reproduced any of these 384
references exactly. The reference itself often failed the assertion check. This
comparison gives limited grounds to prefer either kind of evidence for
preserving Meaning. See the [per-direction scores](results/reading.tsv).

## How a round trip can go wrong

After the reading we also [checked](probes.py) the older-to-current rewrites of
the independent contemporary statements in the main study. Here are three
selected changes that passed the reverse check both from Start and after six
supplied positions. On each complete proposal at least one reader rejected
preservation of the assertion.

| Original word in context | Proposed | Forward votes | Original restored | Reverse votes |
| ------------------------ | -------- | ------------: | ----------------- | ------------: |
| cross the river          | Nile     |         3 / 9 | river             |       15 / 26 |
| post office              | position |         3 / 8 | office            |         3 / 5 |
| film screen              | curtain  |       13 / 17 | screen            |       13 / 16 |

A spelling that can come back to its source may do so through a completely
different use of that spelling. In the [additional counts](results/probes.txt),
among complete drafts from Start that introduced new lexical spellings in
current English, both readers accepted the assertion for 21 of 27 cases where
all the relevant changes reversed and 36 of 60 others. The number and kinds of
changes can differ across these groups. With six positions supplied we exclude
any draft whose first changed interval might straddle the cut.

## Reproduction

Start with the [main ledgers](../reproduce.md) and run from the repository root.
The retained [plan](plan.md) and first programs appear in
[the initial manifest](before.sha256). The contemporary check came later.

```sh
p=ai/training/editions/write
d=tmp/symbols/editions/write
m=ai.training.editions.write
sha256sum --quiet -c "$p/reverse/before.sha256"
for s in dev test; do python3 -m "$m.reverse.drafts" "$s"; done
sha256sum --quiet -c "$p/reverse/issued.sha256"
for s in dev test; do python3 -m "$m.reverse.score" "$s"; done
python3 -m "$m.reverse.reading" score > "$d/reverse/reading.tsv"
python3 -m "$m.reverse.probes" > "$d/reverse/probes.txt"
for f in "$p/reverse/results/"*; do cmp "$f" "$d/reverse/$(basename "$f")"; done
python3 -m "$m.compare" "$p/reverse/results/test.whole.tsv" --metric matched --baseline full
python3 -m "$m.compare" "$p/reverse/results/test.paired.tsv" --metric win --contrast loss
python3 -m "$m.compare" "$p/reverse/results/reading.tsv" --metric both_up --contrast both_down
```

The reading scorer reconstructs the masked assignments and uses the recorded
ballots. Its optional prepare action writes the masked packets for inspection.
Gathering fresh responses replaces the ballots and is not part of a replay.
