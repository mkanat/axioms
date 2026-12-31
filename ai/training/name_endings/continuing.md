# Continue the prose after proposing a name

> The Military Ordinariate of Venezuela is a Latin

The first decision was to add `Church` and end the name. A direct vote from the
rows aligned on `Latin` wrote **church ecclesiastical territory or diocese of**.
Re-aligning on `Latin Church` in different training introductions wrote **church
military ordinariate of the catholic**. All six positions match the
[test article](https://en.wikipedia.org/?curid=27230456).

Why? Training introductions about
[Austria](https://en.wikipedia.org/?curid=27231143),
[Canada](https://en.wikipedia.org/?curid=22464071) and
[Ecuador](https://en.wikipedia.org/?curid=27229348) use the same pattern. They
agree with the prompt at five of six positions before `Latin Church`, and on the
earlier Masses `military`, `ordinariate` and `is`. This is a useful repeated
form. The evidence is much weaker when the local pattern is unfamiliar.

A counterexample begins
[Arthur Ashe and Stan](https://en.wikipedia.org/?curid=65872653). Direct
continuation gave `smith were the`, which is right. Re-aligning on `Stan Smith`
gave `smith won the`.
[Another training article](https://en.wikipedia.org/?curid=31069686) also put
`Arthur Ashe and` before `Stan Smith` and `won` next. Position and the
identities of both players left the event ambiguous.

These experiments followed the [name study](README.md) on the same
introductions. The generator sees no titles or following text. All choices use
the paper's positions, alignment by Mass and changes of origin. The agreement
tests, cutoffs and procedures below are experimental. The results are
exploratory, including the tests added after seeing earlier results on these
pages.

## Does choosing a boundary first help?

[Begin with the same head sample](successor.py), up to 2,048 training uses
before filtering. At most one per article survives. Take the next six Masses
from each of these rows or stop at End of article, including End. Use the same
joint agreement and ties as for inferring names. The direct rule chooses the
next Mass, then keeps only rows agreeing with it. Repeat, keeping each row's
original agreement score.

Three alternatives commit to a longer unit. **Spelling** first writes the
inferred name and restricts the remaining vote to rows beginning that way.
**Edge** further restricts it to rows where we inferred exactly that endpoint.
**Grouped** votes on the proposed name plus one further token as a single
Collection, then continues from rows matching the chosen text. The score here
checks literal text. A rule can recover the right stream of words despite
putting the boundary in the wrong place.

| Test on longer references               |  Cases | Direct | Spelling |   Edge | Grouped |
| --------------------------------------- | -----: | -----: | -------: | -----: | ------: |
| First new Mass                          | 25,075 | 13,628 |   13,521 | 12,271 |  11,896 |
| Through the reference                   | 25,075 | 11,937 |   11,879 | 10,957 |  10,566 |
| Through the reference and one more Mass | 25,075 |  6,715 |    6,709 |  6,425 |   6,391 |
| If the next Mass was alphabetic         | 10,256 |  2,110 |    2,083 |  1,915 |   1,917 |
| If punctuation                          | 14,386 |  4,580 |    4,601 |  4,482 |   4,446 |
| If End of article                       |    153 |      2 |        2 |      1 |       1 |
| If other, including numbers             |    280 |     23 |       23 |     27 |      27 |

The last four rows divide the third. A punctuation token has no alphanumeric
characters. Requiring a boundary gained 181 cases and lost 471 relative to
direct on the third row. For one-word references, requiring a boundary helped
when the next Mass was punctuation (10,009 versus 9,634 out of 15,512) and hurt
when alphabetic (3,765 versus 4,340 out of 15,458). Overall for singletons it
went from 14,319 to 14,142 out of 35,002.

## Can the inferred Collection locate other useful positions?

[Set aside every training row](after_name.py) used to infer a name. Align on the
**first** Mass again in a different sample and take the Mass after whatever name
was proposed there. Or align on the **last** Mass of the inferred name and take
the next token. Or align on the **whole** predicted spelling with capitalized
endpoints and take the next token. The last option can include a continuation of
a longer name.

For a single Mass use up to 2,048 positions midway across equal divisions of the
index order. For a longer spelling take up to 2,048 occurrences indexed by the
last two or three tokens, checking the full spelling afterward. Discard excluded
rows and keep at most one qualifying use per training introduction. Compare the
modal next Mass with a vote using earlier context. For first and whole, count
agreements before the name. For last, include the written part of the name
before the final Mass in the prompt. The scripts also report the last Mass
without this restoration.

First ask what this operation does **conditional on getting the name right**. Of
the 10,061 correct longer names, 6,602 had an additional whole-name witness. Use
the original edge decision if there is none. Exact name and next Mass together
rose from 5,808 to 6,014 out of all 25,075 longer cases (722 gains, 516 losses).
Writing only a comma, period or End after the same inferred name gave 2,663,
2,906 and 57 respectively. These counts require the inferred endpoint itself to
be correct, unlike the first table.

On 6,580 of those 10,061 correct names each alternative had at least two
additional articles. In a [further control](equal.py) take the same number of
supporting rows for each origin per question. Use the smallest available count
of the three, evenly spaced in training order.

| Rows and scoring             | Cases | First |  Last | Whole |
| ---------------------------- | ----: | ----: | ----: | ----: |
| All available, with context  | 6,580 | 3,422 | 3,468 | 3,919 |
| Equal counts, modal          | 6,580 | 2,132 | 2,423 | 3,211 |
| Equal counts, with context   | 6,580 | 3,124 | 3,222 | 3,902 |
| Same, alphabetic successors  | 2,598 |   661 |   857 | 1,161 |
| Same, punctuation successors | 3,865 | 2,450 | 2,362 | 2,723 |

Among the equal-count cases, 522 different whole names had multiple possible
next Masses across the held-out rows. With context, aligning on the whole name
gave 2,401 correct in 4,309 cases. Exchange the earlier prose among uses of that
very same name, keeping its frequencies. Expected hits fall to 1,689.51. Modal
gives 1,905 under either pairing. Thus even with the identity of the name fixed,
earlier prose helps select what should follow. The conditional test favors
frequent, easier names. The next test requires no correct-name filter.

## Change origin only after both votes agree

[Try this in free continuation](renew.py). Start with the direct six-position
vote. If it begins with the same **nonempty addition** the name vote proposed,
keep that addition, use the full proposed name as a new origin, then resume the
direct procedure to reach six positions. Otherwise leave the original text
unchanged. If the new origin has no witnesses, keep the direct answer.

The **other** column excludes every row in the original sample of capitalized
heads. **Any** uses the same whole-name lookup without this exclusion. **Last**
uses the final word with the completed prefix in different rows. **Edge**
applies the first table's boundary rule only when the votes agree. In all cases
the triggering event depends only on predictions.

| Exact consecutive positions, longer references | Eligible | Direct |   Edge |  Other |    Any |   Last |
| ---------------------------------------------- | -------: | -----: | -----: | -----: | -----: | -----: |
| 1                                              |   25,075 | 13,628 | 13,628 | 13,628 | 13,628 | 13,628 |
| 2                                              |   25,075 |  8,256 |  8,153 |  8,385 |  8,448 |  7,527 |
| 3                                              |   24,977 |  5,166 |  5,105 |  5,485 |  5,570 |  3,969 |
| 4                                              |   23,218 |  3,560 |  3,534 |  3,884 |  3,958 |  2,454 |
| 5                                              |   22,489 |  2,783 |  2,768 |  3,089 |  3,149 |  1,704 |
| 6                                              |   21,871 |  2,129 |  2,118 |  2,392 |  2,451 |  1,096 |

Eligibility requires enough actual positions, including End once. For **all**
reference lengths, six positions rose from 4,182 to 4,448 with other rows and
4,511 with any matching rows, out of 51,124. A longer proposed name can leave
less room for subsequent words. Check the same reference-relative endpoint as in
the first table as well.

| Through name and one more Mass  |  Cases | Direct |   Edge |     Other |       Any |   Last |
| ------------------------------- | -----: | -----: | -----: | --------: | --------: | -----: |
| 1-word name                     | 35,002 | 14,319 | 14,319 |    14,319 |    14,319 | 14,319 |
| 2                               | 16,791 |  4,857 |  4,866 |     4,964 |     5,024 |  4,131 |
| 3                               |  5,473 |  1,248 |  1,231 |     1,326 |     1,336 |  1,113 |
| 4                               |  1,699 |    281 |    275 |       300 |       306 |    245 |
| 5                               |    895 |    300 |    300 |       310 |       311 |    282 |
| 6                               |    217 |     29 |     29 |        27 |        28 |     23 |
| All longer names                | 25,075 |  6,715 |  6,701 | **6,927** | **7,005** |  5,794 |
| Longer, then an alphabetic word | 10,256 |  2,110 |  2,018 |     2,246 |     2,278 |  1,833 |
| Longer, then punctuation        | 14,386 |  4,580 |  4,656 |     4,649 |     4,697 |  3,951 |

The votes agreed on 16,337 longer prompts, including 9,899 correct boundaries
with the right spelling. Through the name and one more Mass, other introductions
gained 726 and lost 514 cases over direct. Giving each of the 16,783 distinct
longer references equal weight yields 20.737% direct, 20.955% with other
introductions and 21.408% with any. By title, the other-row count rose for 383
and fell for 277. Development with a 512-occurrence limit gave 5,734 direct,
5,989 other and 6,105 any out of 25,179.

[Check local repetition](changes.py). Of 24,922 longer cases where a token
followed, 101 entire prefixes through that extra Mass were in training. On
13,746 even the last three words before the name, the name and that one extra
Mass never occurred together. There the counts were **1,302 direct, 1,308 other
and 1,333 any**. Repeat the check for all six-position targets, including
singleton names.

| Head and six reference tokens in training  |  Cases | Direct | Other |   Any |  Last |
| ------------------------------------------ | -----: | -----: | ----: | ----: | ----: |
| Present with all three preceding tokens    |  9,826 |  3,604 | 3,852 | 3,902 | 2,660 |
| Present without those three                |  4,619 |    317 |   329 |   341 |   230 |
| Absent                                     | 35,276 |      0 |     0 |     0 |     6 |
| Scored separately because the sixth is End |  1,403 |    261 |   267 |   268 |   220 |

Of the 266 extra exact answers using other rows, 248 came from the first group.
This is where the same local form recurs in training. Both direct and whole-name
procedures require the next six positions to have occurred with the supplied
head. Moving to the last Mass alone can break that requirement. Of 5,641 such
unfamiliar proposals, six matched. Only one of these six was unfamiliar after
dropping the head. See the
[experiment transferring the ending of a different name](transfer.md) for what
can be constructed with no extra clue. The [initials experiment](letters.md)
separately addresses new spellings with extra letters supplied.

## Reproduce

After the [main experiment](README.md), run the following from the root. Each
writer reads prefixes and any earlier predictions. The separate scorers join
them to the original article only after writing. `added` and `lost` compare the
third proposal with direct, meaning edge in `successor` and other in `renew`.

```sh
python3 -m ai.training.name_endings.explain --prompt \
  'The Military Ordinariate of Venezuela is a Latin'
for split in dev test
do
  cap=512
  if [ "$split" = test ]; then cap=2048; fi
  for step in successor after_name equal renew
  do
    python3 -m "ai.training.name_endings.$step" "$split" --limit "$cap"
    python3 -m "ai.training.name_endings.$step" "$split" --limit "$cap" --score
  done
  python3 -m ai.training.name_endings.changes "$split" --limit "$cap"
done
```

See [prediction checksums](predictions.sha256). Text excerpts are from
[Structured Wikipedia](../corpus/README.md), Wikipedia contributors,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), tokenized and
sometimes case folded.
