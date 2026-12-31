# Ordinary first uses on a larger split

The [original test](../README.md) contained just **14** short spellings for
which we could offer two different real followers of two different natural
readings. This [follow-up](design.md) yielded **1,621**. We chose it after
seeing the original results and reused articles from the original training
collection. Treat it as an internal check.

**The clearest directional result came from subsequent uses of the short
spelling after a name had been supplied.** Those positions favored the original
allocation of two given followers 187 times and the crossed one 107 times, with
1,327 ties. Checking the preceding position gave 81 against 81. Open
continuation was much harder. Using those later positions corrected 267 next
tokens and spoiled 256 in 19,919 attempts.

## An example where the distinction matters

Consider two new uses of `ATP`. The reader recovered both longer names. Set the
inferred name at the origin, then look for a **subsequent ATP** on an earlier
page that paired the same name with ATP. Count the pages supplying the given
word one position to its right.

| First use and inferred reading                                                  | `tour` | `equipment` | Ordinary open choice | After checking the reading |
| ------------------------------------------------------------------------------- | -----: | ----------: | -------------------- | -------------------------- |
| [Association of Tennis Professionals](https://en.wikipedia.org/?curid=49536899) |     59 |           0 | tour                 | tour                       |
| [Automatic Train Protection](https://en.wikipedia.org/?curid=1185101)           |      0 |           1 | tour                 | system                     |

The two articles actually continued with `tour` and `equipment`, respectively.
The [tennis](https://en.wikipedia.org/?curid=11592295) and
[rail](https://en.wikipedia.org/?curid=38293075) witnesses support a unique
allocation when those two options are given. In open completion a single witness
for `equipment` cannot force a switch to it under our two-witness rule. This
example was picked after scoring, from the small set with symmetric coverage,
two exact names and two alphabetic followers. These articles include lists and
headings. The linked tennis witness is a standalone line after the references.

## Split and eligibility

We split the training pages by a fresh hash of page ID, yielding 3,126,945
source and 3,122,214 target articles. We recomputed eligibility on the source.
There were 7,340 eligible short spellings with 89,048 longer names from 351,846
article and spelling combinations. Even the case variants used to search for the
longer names came only from source articles. The search found 5,802,781 eligible
full-name occurrences there. The writer needed 4,689,328 for the spellings in
the new questions.

Of 35,761 first uses in target articles with a link later on the page, 8,391 had
already shown the complete reference name. Applying this screen and requiring a
short spelling with two supported source readings left 19,919 cases, covering
3,827 short spellings across 18,172 articles. The exact reference name was a
candidate 17,858 times. All cases count.

| Exact name from the earlier passage                     | Correct |
| ------------------------------------------------------- | ------: |
| Most widely attested name                               |  13,892 |
| Last eight signed positions                             |  13,693 |
| Shared words in one passage                             |  14,856 |
| Shared words, then signed offsets                       |  14,784 |
| Shared words, dropping all candidate components         |  14,701 |
| Allow different pages to witness each word for a name   |  15,039 |
| Shared words and offsets, rotating the name assignments |  11,737 |

The original reading rule corrected 1,795 names and spoiled 903 against the most
widely attested answer. The gain was 4.48 percentage points per case and 8.07
points when each spelling counted equally. Matching individual words across
different source pages for a name did particularly well here. It trailed the
original rule in the primary natural test, 479 against 494.

| Open next position                                         | All 19,919 | Alphabetic targets, 13,129 |
| ---------------------------------------------------------- | ---------: | -------------------------: |
| Ordinary short use                                         |      5,934 |                      3,286 |
| Check against subsequent uses with inferred name           |      5,945 |                      3,319 |
| Check against subsequent uses with rotated assignments     |      5,880 |                      3,257 |
| Check against subsequent uses pooling all readings         |      5,869 |                      3,271 |
| Check against subsequent uses with supplied name           |      5,988 |                      3,342 |
| Move the origin to the inferred full name                  |      1,809 |                        443 |
| Pool full names, switch only at a longer matching interval |      5,992 |                      3,277 |

The supplied name is a diagnostic unavailable to the writer. The alphabetic
subset was determined only at scoring time.

## Two offered followers

Keep one pair per spelling in the fixed order of the [design](design.md). The
names and actual followers must both differ between articles. Give one point for
each permitted placement of one of the two followers next to its assigned name.
Compare the two observed placements to the two exchanged ones.

| Source of permissions for inferred names  | Original better | Equal | Crossed better | Strict original / crossed |
| ----------------------------------------- | --------------: | ----: | -------------: | ------------------------: |
| Subsequent short use, +1                  |             187 | 1,327 |            107 |                    15 / 2 |
| Subsequent short use, −1                  |              81 | 1,459 |             81 |                     0 / 2 |
| Full name, +1                             |             201 | 1,231 |            189 |                     9 / 3 |
| Full name, −1                             |             143 | 1,335 |            143 |                     3 / 1 |
| Full name, +1 shifted within local groups |             188 | 1,237 |            196 |                     6 / 1 |

The strict comparison keeps exactly one permitting name per token and one
permitted token per name, as in the ATP example. Only 17 subsequent-use pairs
and 12 full-name pairs pass at +1. Most advantages therefore depend on one-sided
evidence. In the reversed checks, paragraph Start matches paragraph End as the
boundary value.

- At +1 after subsequent short uses, rotating the proposed readings gave 129
  original against 104 crossed. Supplying the actual readings gave 344
  against 133. Of 548 pairs with both followers alphabetic, inferred readings
  gave 64 against 27.
- At +1 after full names, rotating the proposed readings gave 176 against 201.
  Supplying the actual readings gave 340 against 216. Rotating the following
  tokens within groups with identical initials and preceding token changed
  3,390,148 of 4,689,328 observations. With those shifted observations even the
  supplied readings still gave 277 against 234. Local arrangements and unequal
  coverage can explain part of the apparent advantage.
- Only 49 pairs had identical local inputs to the ordinary next-token rule.
  Inferred names gave three against one with subsequent short uses and seven
  against six with full names. No full-name pair there had strict coverage. This
  is too little evidence to separate the name from the immediate local
  surroundings.

## Feeding a guessed position back into the reading

After the comparisons above we tried [one more inference](feedback.md). Take the
proposed next token and ask whether the inferred name permits it after a
subsequent short use. Keep the name if it does. Otherwise repeat the passage
alignment among names that permit that token on two source pages, keeping the
prior answer if there are none. Start with 14,784 correct names in 19,919 cases.

| Position supplied to the name check    | Names changed | Corrected | Spoiled | Correct now | At −1 instead | With rotated links |
| -------------------------------------- | ------------: | --------: | ------: | ----------: | ------------: | -----------------: |
| Ordinary next guess                    |           936 |       294 |     364 |      14,714 |        14,730 |             14,720 |
| Guess already checked against the name |           659 |       236 |     198 |      14,822 |        14,701 |             14,674 |
| Actual next token, revealed later      |           576 |       259 |     160 |      14,883 |        14,707 |             14,745 |

**Why did the loop stop?** A changed token already has two witnesses under the
current name, so feeding it back must preserve that name. If the token stays at
the ordinary guess and the name changes, the new name already has two witnesses
for the guess. Rechecking the token must preserve it. All 19,919 cases reached
this fixed point in at most one return to the name.

The gain of 38 names has a specific explanation. The checked guess suppresses
277 of the ordinary guess’s revisions, including 58 corrections and 166
mistakes. It adds no new observations. Waiting to see the actual next token
instead gained 99 names. Among 11,910 cases whose actual follower was alphabetic
and appeared in no candidate name, the checked guess improved the initial 9,266
to 9,331. Observing the next token improved it to 9,404. Even rotating the links
when that token was available raised the count to 9,317.

## Replay

First run the training preparation in the [main instructions](../replay.md). The
fresh scan adds about 0.8 GiB of temporary data. The following commands take
about six minutes on the original machine. The source search traverses the whole
text file. Only source rows enter position counts.

```sh
base=ai.training.initials.expand.internal
data=tmp/symbols/initials/expand/internal
study=ai/training/initials/expand/internal
mkdir -p "$data"
sha256sum -c "$study/design.sha256" "$study/before.sha256" "$study/feedback.sha256"
python3 -m unittest "$study"/test*.py
python3 -m "$base.source" > "$data/prepare.log"
python3 -m "$base.collect" > "$data/write.log"
sha256sum "$data/answers.jsonl" > "$data/answers.sha256"
python3 -m "$base.report" > "$data/report.log"
python3 -m "$base.feedback" > "$data/feedback.log"
sha256sum "$data/expanded/"*.tsv > "$data/expanded.sha256"
sha256sum -c "$study/checks.sha256"
```

The design was recorded before partitioning. The second manifest includes the
programs as of the first answer run. The feedback design and program were
recorded separately before evaluating the loop. An independent implementation
reconstructed the split and compared the ledger and scoring tables. The articles
are by
[English Wikipedia contributors](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
