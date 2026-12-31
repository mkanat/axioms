# Let the first Collection return on any opening

Can the last few words predict a new use of the opening name, even without a
second shared phrase? The [earlier trial](../returns/README.md) chose openings
using a shared pair B after the first Collection X, together with the final
three positions C. Call that screen K. Here **Own** makes its decision without
that screen or the chosen boundaries of B and C. It checks the first few
positions and the longest continuous ending S found on at least three training
pages.

Outside K, Own supplied **757 additional exact sixes and lost 230** on test.
This is a gain of about 0.021 percentage points over all 2,543,260 such openings
with six tokens left. Only 33,923 of them got a marked reply. The gains
concentrated on returns of one Mass.

Two four-token openings show both directions. Neither could enter K, which needs
at least six visible positions. The same ending `railway station is` occurs
7,772 times. Whole chooses `a railway station serving the town`. Counting
returns of the opening X instead gives 165 votes to `a railway station in X ,`,
the unique leading proposal. Its earliest witness is
[Wishaw](https://en.wikipedia.org/?curid=4255805).

| Opening                                                                 | Own writes                       | Which matches?     |
| ----------------------------------------------------------------------- | -------------------------------- | ------------------ |
| [Dumbreck](https://en.wikipedia.org/?curid=4261499) railway station is  | a railway station in dumbreck ,  | Own on development |
| [Inverurie](https://en.wikipedia.org/?curid=4274556) railway station is | a railway station in inverurie , | Whole on test      |

Both leads pass the passage overlap screen. The six tokens supplied for Dumbreck
never appeared together in any training paragraph. A choice that describes a
possible phrasing can still miss the author's phrasing.

## How to write

Find the [literal ending](../README.md) S. With no supported ending, abstain. At
each occurrence in training ask if that lead repeats its own initial X starting
in the next six positions. X ends before S, has one to five positions and
alphabetic ends, and contains an alphabetic Mass used fewer than 100,000 times.
New spellings qualify. Choose the earliest full return, taking the longest
eligible X there.

Count one vote per occurrence for the complete following six or through End. A
returned X contributes markers, one per position to write, shifting the rest
accordingly. With no return keep the literal vote. **Own** uses the most
frequent returned width allowed in the new opening. Take the earliest witness in
a tie and the shortest legal width if none were observed. **One** checks only
width one on both sides.

Use the earliest training witness to break ties among complete proposals. Fill
the markers from the visible opening when a marked vote wins with at least two
supporters. Otherwise use Whole, the most frequent literal continuation of S. If
no legal X fits, keep Whole too.

## All nonempty openings

We [planned this extension](plan.md) after scoring the original K subset. We
kept both writers unchanged and checked that their switches, including winning
votes and answers, matched on every shared opening. The test of extending the
method concerns **outside K**. Counts on all openings mix the new cases with
those previously measured.

A supported S left room for a legal X on 2,770,873 of 3,180,410 development
openings and 2,740,857 of 3,154,827 test openings. Own actually proposed a
return on 53,323 development openings and 51,702 test openings. Those counts
include openings just before End.

- **Distinct** requires at least two training pages and two different opening
  Collections among those voting for Own's winner.
- **Untied** requires that winner to be unique.
- **Shift** leaves the winning vote intact but copies from one position later
  within the visible opening.
- **Prefer** uses the [parent experiment](../../README.md) where it supplies a
  marked reply. **Prefer then Own** tries Own if that fails.

Next and Full include early End. Six requires six real tokens ahead, and each
reply is written without correction. Clear excludes whole leads that occur in a
training paragraph or share at least 32 contiguous tokens with one.

| Rule            | Development six | Test next | Test full |  Test six | Clear test six |
| --------------- | --------------: | --------: | --------: | --------: | -------------: |
| Openings        |       2,798,816 | 3,154,827 | 3,154,827 | 2,774,261 |      2,626,432 |
| Whole           |         168,920 | 1,050,895 |   311,751 |   166,978 |        117,842 |
| One             |         171,102 | 1,052,894 |   314,302 |   169,080 |        119,728 |
| Own             |         171,452 | 1,053,817 |   314,655 |   169,449 |        120,035 |
| Distinct        |         171,486 | 1,053,810 |   314,743 |   169,538 |        120,108 |
| Untied          |         171,405 | 1,053,512 |   314,632 |   169,424 |        120,001 |
| Shift           |         167,017 | 1,051,262 |   309,772 |   165,251 |        116,662 |
| Prefer          |         170,994 | 1,052,444 |   314,107 |   169,055 |        119,696 |
| Prefer then Own |         171,754 | 1,054,101 |   314,918 |   169,800 |        120,414 |

Prefer then Own adds 745 exact test sixes to Prefer. Of these net gains, 218 are
on the earlier K openings and 527 outside. Against Whole it gains 3,436 and
loses 614, with net gains on 1,108 pages and losses on 309. For just the next
position, the [literal Column rule](../README.md) already gets 1,222,759 right.

## Outside K

Here the reference has six real tokens. Switches count marked winners including
those that spell out the same reply as Whole. Gains and losses count exact
changes against Whole. A page with both is counted by its net change.

| Split and rule       |  Openings | Switches | Gains | Losses | Pages ahead | Pages behind |
| -------------------- | --------: | -------: | ----: | -----: | ----------: | -----------: |
| Development Own      | 2,564,651 |   35,078 |   741 |    197 |         396 |          136 |
| Development Distinct | 2,564,651 |   27,947 |   724 |    150 |         388 |          108 |
| Test Own             | 2,543,260 |   33,923 |   757 |    230 |         386 |          138 |
| Test One             | 2,543,260 |   15,264 |   629 |    113 |         320 |           74 |
| Test Distinct        | 2,543,260 |   27,205 |   748 |    137 |         381 |          109 |
| Test Untied          | 2,543,260 |   29,814 |   735 |    199 |         372 |          120 |
| Test Shift           | 2,543,260 |   33,923 |    22 |  1,350 |          17 |          462 |
| Clear test Own       | 2,413,310 |   32,305 |   709 |    193 |         362 |          122 |
| Clear test Distinct  | 2,413,310 |   26,291 |   701 |    119 |         358 |           97 |

Requiring distinct pages and forms eliminates 93 losses at the cost of nine
gains on test. Requiring a unique winner changes the balance less. The Shift
comparison shows that which positions supply the copied Masses matters greatly.
Further [placement checks](placement/README.md) keep the Masses but move the
proposed return, and keep the offset but supply the training donor's spelling.

### Counting nearby cuts once

For each grouping, retain the first activation in page and cut order before
checking reference length. A predicted return is identified by page, absolute
start and width. Both its location and X spelling can stay the same as the
opening grows.

| Test outside K, Own        | Switches with six ahead | Gains | Losses |
| -------------------------- | ----------------------: | ----: | -----: |
| First per visible prompt   |                  33,920 |   757 |    230 |
| First per predicted return |                  27,459 |   374 |    129 |
| First per X spelling       |                  15,651 |   290 |     88 |
| First per page             |                  16,900 |   317 |     94 |
| Single Mass X              |                  17,757 |   624 |    117 |
| Longer X                   |                  16,166 |   133 |    113 |
| All of X in six            |                  30,739 |   720 |    199 |
| Only part of X in six      |                   3,184 |    37 |     31 |

### How often has the first Mass appeared?

Count the first Mass alone throughout the training leads. A frequent first Mass
can still begin a longer X with a rarer Mass in it. Each row below counts every
activated test proposal outside K with six real tokens ahead. Here multiple
openings can concern the same return.

| Prior occurrences | Switches | Gains | Losses |
| ----------------- | -------: | ----: | -----: |
| None              |    1,343 |    56 |     19 |
| 1 to 9            |    2,591 |   149 |     21 |
| 10 to 999         |    7,542 |   367 |     58 |
| 1,000 to 99,999   |    8,868 |    91 |     52 |
| At least 100,000  |   13,579 |    94 |     80 |

## What had never appeared in training?

For each activated Own reply, search the
[training leads](../../../corpus/README.md) and then every paragraph of the
[full articles](../../../corpus/articles/README.md) for X, the actual six and
the proposed six. Never cross paragraph boundaries. The two counts of six
exclude End separately. For example, a reply can have six real tokens even when
its reference stops earlier. A novel exact hit must match all six and be absent
from the training source.

| Own sample                                   | Proposals of six | Absent from leads | Absent from full training | Exact hits absent from full training | Pages with such hits |
| -------------------------------------------- | ---------------: | ----------------: | ------------------------: | -----------------------------------: | -------------------: |
| Development outside K                        |           33,312 |            29,676 |                    29,366 |                                  353 |                  223 |
| Test outside K                               |           32,118 |            28,871 |                    28,597 |                                  338 |                  207 |
| Clear test outside K                         |           30,531 |            27,838 |                    27,578 |                                  318 |                  196 |
| First per predicted return outside K on test |           25,858 |            24,048 |                    23,818 |                                  202 |                  199 |
| Where Prefer falls back on test              |           37,323 |            33,442 |                    33,119 |                                  425 |                  253 |
| All test                                     |           45,273 |            40,597 |                    40,186 |                                1,873 |                  695 |

For switched test replies outside K, 24,586 of 33,923 six-token references were
absent from full training. Own matched 338 of those. All 338 answers differed
from one another and none occurred in full in their visible openings. Of the
338, 320 contained all of the copied X. For 314 of those, that X was itself
already attested somewhere in full training. In 282 of the 338 every individual
Mass was already familiar from the training leads. A new six can come from
moving familiar pieces.

Another case involves an unfamiliar spelling. On
[Balgarva](https://en.wikipedia.org/?curid=12850398), test row 9,092 at cut 12,
the first Mass was unseen in training leads. The last five positions
`on South Uist in the` supplied four occurrences. Whole wrote
`outer hebrides , scotland . bornish` using
[Bornish](https://en.wikipedia.org/?curid=12794525). The marked winner had two
votes and used `balgarva` in the last position, matching all six. Here the
opening Collection returns across a sentence boundary.

## How short can the opening be?

The earlier screen K needs at least one position in X, two in B and three in C.
After seeing the scores we separated the outside-K openings according to which
of these requirements could still be met. This [additional count](extent.py)
changes no proposals. First take cuts with fewer than six visible positions.
Among the rest, separate those that lack a continuous three-position ending
supported on three training pages.

| Outside K                  | Six ahead | Own switches | Gains | Losses | First per return, gains | First per return, losses |
| -------------------------- | --------: | -----------: | ----: | -----: | ----------------------: | -----------------------: |
| Development, short opening |   305,357 |        4,292 |   157 |     40 |                     110 |                       34 |
| Development, unsupported C |   708,363 |       12,534 |    44 |     18 |                      37 |                       18 |
| Development, remainder     | 1,550,931 |       18,252 |   540 |    139 |                     235 |                       77 |
| Test, short opening        |   303,975 |        4,336 |   186 |     35 |                     123 |                       31 |
| Test, unsupported C        |   702,460 |       12,119 |    45 |     13 |                      37 |                       13 |
| Test, remainder            | 1,536,825 |       17,468 |   526 |    182 |                     214 |                       85 |

Short openings account for 151 of the 527 net additional test sixes. This
includes cases like the four-position railway station prompts. Much less comes
from matching only the last one or two Masses when more of the opening is
visible.

## Try it

The prompt interface needs only the training lead index. Try a new name in the
same prompt to see how the following words change. For example, substituting the
invented spelling `Nuvaftra` for Kofçaz in the
[earlier example](../returns/README.md) gives `the seat of nuvaftra district .`.
The writer has no way to verify the existence of such a district.

```sh
python3 -m ai.training.recurrence.suffix.open.show \
  'Dumbreck railway station is' 'Inverurie railway station is' \
  'Nuvaftra is a town in Kırklareli Province in the Marmara region of Turkey. It is'
```

With the [parent's training tables](../../README.md) available, the
[combined interface](combined.py) tries Prefer, Own and Whole in that order. It
displays the chosen rule and the offset of any return, with zero for the next
position. Both interfaces write one complete proposal through six tokens or End.
They use the same rules as in the tables.

```sh
python3 -m ai.training.recurrence.suffix.open.combined \
  'Kofçaz is a town in Kırklareli Province in the Marmara region of Turkey. It is' \
  'Dumbreck railway station is' 'The frog jumped over the'
```

## Reproduce

Build the [literal results on all openings](../README.md), the
[original returns](../returns/README.md) and the
[parent exposure check](../../README.md) first. Run from the repository root.

```sh
python3 -m unittest ai.training.recurrence.suffix.open.test_open ai.training.recurrence.suffix.open.test_combined
sha256sum -c ai/training/recurrence/suffix/open/before.sha256
out=tmp/symbols/recurrence/suffix/open
for split in dev test
do
    python3 -m ai.training.recurrence.suffix.open.write "$split"
    python3 -m ai.training.recurrence.suffix.open.score "$split" > "$out/$split.score"
    python3 -m ai.training.recurrence.suffix.open.novel "$split" > "$out/$split.novel"
    python3 -m ai.training.recurrence.suffix.open.extent "$split" > "$out/$split.extent"
    python3 -m ai.training.recurrence.suffix.open.audit "$split"
done
sha256sum -c ai/training/recurrence/suffix/open/results.sha256
```

The [writer](write.cpp) avoids re-counting literal proposals when at least one
still has more votes than any marked possibility. The [replay](audit.py) checks
the switches and the rejections without that bound. Both use the same lead
index. All decisions agreed across 1,964,285 distinct eligible development
suffixes and 1,944,641 test suffixes. There was at least one permitted return in
training for 684,184 and 675,986 of those suffixes, respectively. The replay
made 622,620,914 visits to training occurrences for the development prompts and
622,085,679 for test, counting a site once per distinct suffix examined.

The [exposure scan](look.cpp) reads the indexed text in order and checks each
requested spelling in full, counting the first exact occurrence. It agreed on
prior exposure with the [parent's indexed lookups](../../novel.py) for all
25,267 common development queries and 24,851 common test queries. The
tab-separated vote table uses the [earlier fields](../returns/README.md), with
two extra flags for distinct pages and distinct X spellings after the offset. A
dash records that no marked proposal qualified. In the exposure files, the first
four columns give training lead and offset, then full training paragraph and
offset. Negative pairs mean no match.
