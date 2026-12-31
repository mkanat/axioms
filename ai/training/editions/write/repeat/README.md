# Writing from an earlier occurrence

**How the writer used a word earlier in the passage helped it continue the
passage later.** On 2,941 openings from the
[test books](../../../corpus/editions/README.md) we measured the next token
after the opening. The ordinary writer got 1,762 right. Forcing a repeat of the
earlier rendering got 1,275. Looking up how other passages continued after the
same earlier change got **1,861**. Sometimes it helped even when the earlier
words came from the writer itself.

A [further experiment](roles/) uses this same idea to write spellings absent
from all six training editions. A [more difficult test](roles/twins/) holds the
two immediate neighbors identical even when the roles differ. The
[single-word intervention](roles/pivot/) also fixes every other word outside
that interval. A [repeated action](roles/pivot/order/) allows us to exchange two
words and keep the same vocabulary and counts.

## Start from a mistake

In [John 14:15](../senses/) the modern source begins "if you love me, you will
keep". With no opening the writer switched from plural to singular within four
positions. Merely correcting the pronoun leaves a faulty agreement. In this
particular case three different ways of starting over from the earlier change
gave the same two words.

| Treatment of the second "you"                    | Wording                        |
| ------------------------------------------------ | ------------------------------ |
| Ordinary draft                                   | if ye love me, thou shalt keep |
| Patch just that word                             | if ye love me, ye shalt keep   |
| Require an observed proposal beginning with "ye" | if ye love me, ye shall keep   |
| Force "ye" and continue from it                  | if ye love me, ye shall keep   |
| Use training rows with the same earlier change   | if ye love me, ye shall keep   |
| Reference                                        | if ye love me, ye will keep    |

The first proposal constrained to begin with "ye" got 20 of 20 votes at three
matching columns. Reading the later position relative to the earlier change
instead yielded a leading vote of five among nine at two columns. Both departed
from the reference. This example was known while designing the
[follow-up](plan.md). We fixed its writing rules after trying development cases
and before examining the independently authored prompts below.

## Where we intervene

For each distinct lexical spelling X in a source, take the first two occurrences
if separated by at least two positions. Keep the complete source in view. A
first use of X may have been written as Y. With an opening, we supply the
corresponding position from the words already visible. With no opening, we check
whether the ordinary writer made such a single-word substitution itself. Change
just one decision at the second X and continue naturally. Separate requests for
different X in the same source start again with the same ordinary writer.

The [paper](../../../../symbols.md) treats occurrences at different positions
separately. Here one becomes a new origin for the other. **Memory** uses
training rows where the same earlier X became Y. At the second X use the
ordinary [vote](../procedure.md) over these rows, permitting any interval
supported by the evidence. **Repeated** requires the occurrence and the earlier
substitution, dropping only the requirement that Y agree. **Distance** requires
Memory and also equal observed distances between occurrences in each version.
**Narrow** uses Memory only with at least as many local columns as the ordinary
decision. A failed vote keeps that draft.

**Carry** uses the ordinary training passages and requires a proposal starting
with Y. It keeps the original if no such proposal has sufficient support.
**Word** forces the word directly, then continues writing. **Patch** replaces a
single word without rewriting what follows. **Borrow** and **Frequent** apply
Carry using an actual training change of X, drawn in fixed digest order or using
the most frequent such change.

## Natural openings

**Near** supplies the actual target until two visible positions agree with those
preceding the second X. This is a supplied cut in the source. Both versions may
then continue quite differently. The [question builder](cases.py) only needs the
observed target beginning to recognize it. These questions favor alignable
passages with an earlier one-word change. There is **no condition on what
follows** for this first comparison, apart from the number of real positions
available for each length.

| Method   |  Next | Next two | Next six | Whole ending |
| -------- | ----: | -------: | -------: | -----------: |
| Eligible | 2,941 |    2,902 |    2,342 |        2,944 |
| Base     | 1,762 |    1,406 |      512 |          418 |
| Patch    | 1,275 |    1,017 |      362 |          332 |
| Word     | 1,275 |    1,036 |      372 |          340 |
| Carry    | 1,257 |    1,028 |      374 |          333 |
| Borrow   | 1,005 |      842 |      319 |          280 |
| Frequent | 1,041 |      870 |      331 |          294 |
| Repeated | 1,786 |    1,423 |      526 |          422 |
| Distance | 1,762 |    1,413 |      536 |          426 |
| Narrow   | 1,827 |    1,454 |      536 |          433 |
| Memory   | 1,861 |    1,486 |      553 |          454 |

Whole includes three requests at the end. Across all 30 directions, Memory
gained 232 next words against Base and lost 133, with 23 directions up and five
down. On six positions it gained 76 and lost 35, with 14 up and two down.
Against Repeated it gained 100 next words and lost 25, and gained 33 sixes and
lost six. This focuses on the identity of the earlier change.

- With the earlier form more than six target positions away, the next-word
  comparison with Base was 1,335 against 1,263 of 2,061.
- Of 1,512 such requests with the real six positions absent from all training
  editions, the sixes were 354 against 329. With the
  [prior overlap screen](../results.md) instead, 378 against 338 of 1,683 sixes.
- Memory changed the ordinary draft in 524 of the 2,944 requests. It found a
  supported decision on 2,297, often repeating the original decision.

### What if the same word needs a different form?

After writing, locate both positions by requiring the unique two-token flanks in
the source to surround a single lexical word in the reference too. This selects
unusually similar passages and largely guarantees that the next two neighboring
words can be copied. The second occurrence can now be graded at the same source
position even when earlier writing has gone wrong.

| Second word required, Near | Cases | Base right | Word right | Repeated right | Memory right |
| -------------------------- | ----: | ---------: | ---------: | -------------: | -----------: |
| Earlier rendering Y        |   755 |        478 |        755 |            552 |          581 |
| Original X                 |   481 |        434 |          0 |            397 |          407 |
| A third word               |    65 |         10 |          0 |             11 |           15 |
| Total                      | 1,301 |        922 |        755 |            960 |        1,003 |

The gains mostly come when the earlier choice needs to be used again. There is a
cost when the current word should have remained unchanged. The third-word
comparison is small.

### What if the opening is already wrong?

**Early** supplies only through the two positions after the first change.
**Free** supplies no target words. All Free initial drafts must match the
previously sealed Start drafts. A crossed position counts as a miss in local
scores. We read the next six **at the writer's own current position**, even
after an expansion or loss of words.

| Located cases                                               | Base next | Memory next | Base six | Memory six | Six eligible |
| ----------------------------------------------------------- | --------: | ----------: | -------: | ---------: | -----------: |
| Near, 1,301                                                 |       922 |       1,003 |      380 |        420 |          971 |
| Early, 1,301                                                |       916 |         993 |      378 |        416 |          971 |
| Free, 1,301                                                 |       916 |         957 |      378 |        392 |          971 |
| Early, incorrect beginning but right earlier Y, 649         |       466 |         507 |      185 |        197 |          460 |
| Free, incorrect beginning but right earlier Y, 501          |       400 |         434 |      154 |        165 |          360 |
| Last row with Y more than six reference positions away, 402 |       324 |         346 |      139 |        145 |          292 |

In those 501 cases the writer itself supplied the right earlier Y. Memory gained
53 second words and lost 19 against Base. Against Repeated it gained 20 and lost
none. The subset is selected on the earlier draft. In the whole 1,301, both word
positions were correct 544 times against 503 for Base.

This is a weak way of fixing a whole passage. Keeping **all** Free requests,
only 30,110 of 424,825 had both a usable earlier change and an available second
position. Complete matches rose from 2,899 to 2,904, nine gains and four losses.
On 6,557 Early requests they rose from 236 to 254. Multiple requests can involve
the same passage, and a mistake in the beginning prevents an exact ending from
giving an exact whole.

## Hold the source and local words fixed

We gave each of four fresh agents the [same instructions](prompts.md) with a
different setting. Each produced 24 modern instructions, alongside a version
addressing one listener and a version addressing several. The modern source uses
"you" twice. In the older wording the first becomes "Thou" or "Ye". There are at
least ten words between occurrences. All other visible words in a Near request
are the same between the two renderings. The ordinary writer must issue
identical Near continuations. No role label enters the writer.

For 48 instructions, the second pronoun should be the same word again, followed
by a verb whose singular form also changes. For the other 48 the required second
forms are "thee" and "you". Count both responses correct at once. Each cell
below gives the **pronoun alone / pronoun and next word / first six positions /
whole ending**. All sixes are absent across the six training editions.

| Near method | Subjects, 48   | Objects, 48      |
| ----------- | -------------- | ---------------- |
| Base        | 0 / 0 / 0 / 0  | 0 / 0 / 0 / 0    |
| Patch       | 48 / 0 / 0 / 0 | 0 / 0 / 0 / 0    |
| Word        | 48 / 3 / 1 / 1 | 0 / 0 / 0 / 0    |
| Carry       | 48 / 8 / 5 / 4 | 0 / 0 / 0 / 0    |
| Memory      | 0 / 0 / 0 / 0  | 46 / 22 / 15 / 9 |
| Distance    | 0 / 0 / 0 / 0  | 15 / 9 / 6 / 4   |

A change in both outputs gives little assurance of choosing the right
grammatical forms. Memory selected different pronouns for the two audiences on
**all** 48 subject instructions, yet failed to give the required pair even once.
Carry did well at repeating the pronoun, a condition the authoring rules made
particularly easy. It got none of the 20 verb contrasts requiring a two-word
form absent from target training. These failures motivated
[another alignment on the Masses of the words themselves](roles/).

## Reproduction

After [the main replay](../reproduce.md), run from the repository root. The
[initial manifest](before.sha256) includes the four independent inputs. The
[issued manifest](issued.sha256) covers the requests, lexical spellings from
training and the entire response ledgers.

```sh
p=ai/training/editions/write
d=tmp/symbols/editions/write
m=ai.training.editions.write
sha256sum --quiet -c "$p/repeat/before.sha256"
for s in dev test prompts; do python3 -m "$m.repeat.run" "$s"; done
sha256sum --quiet -c "$p/repeat/issued.sha256"
for s in dev test; do python3 -m "$m.repeat.score" "$s"; done
python3 -m "$m.repeat.controlled"
for f in "$p/repeat/results/"*; do cmp "$f" "$d/repeat/$(basename "$f")"; done
python3 -m "$m.compare" "$p/repeat/results/test.local.tsv" --metric word --baseline base
python3 -m "$m.compare" "$p/repeat/results/test.whole.tsv"
python3 -m "$m.compare" "$p/repeat/results/controlled.tsv"
```

The [local](results/test.local.tsv) and [whole](results/test.whole.tsv) tables
store counts per direction. Paired changes count Memory against each other
method, and accepted or approved counts supported Memory decisions across all
methods. The [controlled table](results/controlled.tsv) gives counts by author.
Groups with no eligible items are omitted.
